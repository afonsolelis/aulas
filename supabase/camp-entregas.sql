-- =====================================================================
-- Inteli Camp — entrega dos trabalhos por grupo
-- Banco: aulas_inteli (VPS, PostgREST sem JWT)
--
-- Cada grupo de uma edição do Inteli Camp entrega três materiais: o
-- repositório (endereço e, se quiser, um .zip), a apresentação (pptx, pdf
-- ou html) e o material de negócios. O professor cadastra os participantes,
-- monta os grupos, abre e fecha a entrega e baixa tudo depois.
--
-- Os arquivos ficam no próprio Postgres, porque o projeto não tem serviço
-- de armazenamento. Cada arquivo é gravado em partes de até 1 MiB
-- (camp_partes), enviadas em base64 pelo navegador, uma chamada por parte.
--
-- Desenho de acesso, igual ao da prova: nenhuma tabela tem policy e nenhuma
-- é legível pelo papel anon. Todo acesso passa por funções security definer.
--   Participante: lê o nome dos grupos e a situação de cada entrega
--                 (camp_estado) e envia material enquanto a entrega está
--                 aberta. Não lê a lista de participantes, o endereço do
--                 repositório nem o conteúdo de arquivo algum.
--   Professor:    entra com o token da edição (camp_prof_entrar) e recebe
--                 uma sessão, exigida por todas as demais funções.
--
-- O token do professor é curto (seis dígitos). Por isso, diferente da
-- prova, o limite de tentativas vale também para o token correto: oito
-- falhas em cinco minutos recusam qualquer entrada nova nesse intervalo.
-- A sessão já aberta no navegador do professor não passa por esse limite,
-- de modo que uma sequência de chutes não interrompe quem já entrou.
--
-- O hash do token não é versionado: um token de seis dígitos se descobre
-- pelo hash em instantes. A edição e o token entram pelo arquivo privado
-- supabase/private/camp-entregas-<edição>.sql, no formato de
-- supabase/camp-entregas-seed.example.sql.
--
-- Idempotente: pode ser reaplicado sem apagar dados.
-- =====================================================================

begin;

-- ---------------------------------------------------------------------
-- Tabelas
-- ---------------------------------------------------------------------

create table if not exists camp_edicoes (
  slug       text primary key,
  titulo     text        not null,
  aberta     boolean     not null default false,
  token_hash text        not null,
  criada_em  timestamptz not null default now()
);

create table if not exists camp_tentativas (
  id          bigint generated always as identity primary key,
  edicao_slug text        not null,
  ok          boolean     not null,
  em          timestamptz not null default now()
);
create index if not exists camp_tentativas_janela on camp_tentativas (edicao_slug, em desc);

create table if not exists camp_sessoes (
  id          uuid primary key default gen_random_uuid(),
  edicao_slug text        not null references camp_edicoes(slug) on delete cascade,
  criada_em   timestamptz not null default now()
);

create table if not exists camp_grupos (
  id          bigint generated always as identity primary key,
  edicao_slug text not null references camp_edicoes(slug) on delete cascade,
  nome        text not null,
  repo_url    text,
  repo_por    text,
  repo_em     timestamptz,
  unique (edicao_slug, nome)
);

create table if not exists camp_alunos (
  id          bigint generated always as identity primary key,
  edicao_slug text not null references camp_edicoes(slug) on delete cascade,
  nome        text not null,
  grupo_id    bigint references camp_grupos(id) on delete set null,
  unique (edicao_slug, nome)
);

create table if not exists camp_arquivos (
  id          uuid primary key default gen_random_uuid(),
  grupo_id    bigint      not null references camp_grupos(id) on delete cascade,
  tipo        text        not null check (tipo in ('repositorio', 'apresentacao', 'negocios')),
  nome        text        not null,
  mime        text        not null default '',
  tamanho     bigint      not null,
  partes      int         not null,
  enviado_por text        not null,
  completo    boolean     not null default false,
  criado_em   timestamptz not null default now()
);
create index if not exists camp_arquivos_grupo on camp_arquivos (grupo_id);

create table if not exists camp_partes (
  arquivo_id uuid  not null references camp_arquivos(id) on delete cascade,
  n          int   not null,
  dados      bytea not null,
  primary key (arquivo_id, n)
);
-- pptx, pdf e zip já são comprimidos: guardar sem tentar comprimir de novo.
alter table camp_partes alter column dados set storage external;

alter table camp_edicoes    enable row level security;
alter table camp_tentativas enable row level security;
alter table camp_sessoes    enable row level security;
alter table camp_grupos     enable row level security;
alter table camp_alunos     enable row level security;
alter table camp_arquivos   enable row level security;
alter table camp_partes     enable row level security;

revoke all on camp_edicoes, camp_tentativas, camp_sessoes, camp_grupos,
              camp_alunos, camp_arquivos, camp_partes from public, anon, authenticated;

-- ---------------------------------------------------------------------
-- Limites
-- ---------------------------------------------------------------------
-- Parte: 1 MiB. Arquivo: 100 MiB. Grupo: 400 MiB. Edição: 8 GiB.
-- A entrega é escrita por anon enquanto está aberta; os tetos impedem que
-- um envio abusivo ocupe o disco da VPS.

create or replace function camp__extensao_ok(p_tipo text, p_nome text)
returns boolean language sql immutable as $$
  select case p_tipo
    when 'repositorio'  then lower(p_nome) ~ '\.(zip)$'
    when 'apresentacao' then lower(p_nome) ~ '\.(pptx|ppt|pdf|html|htm|zip|key|odp)$'
    when 'negocios'     then lower(p_nome) ~ '\.(pdf|docx|doc|xlsx|xls|pptx|ppt|csv|txt|md|html|htm|png|jpg|jpeg|zip|odt|ods|odp)$'
    else false end;
$$;

create or replace function camp__sessao_ok(p_edicao text, p_sessao uuid)
returns boolean language sql stable security definer set search_path = public as $$
  select exists (select 1 from camp_sessoes
                  where id = p_sessao and edicao_slug = p_edicao
                    and criada_em > now() - interval '30 days');
$$;

-- ---------------------------------------------------------------------
-- Participante
-- ---------------------------------------------------------------------

create or replace function camp_estado(p_edicao text)
returns jsonb language sql stable security definer set search_path = public as $$
  select coalesce((
    select jsonb_build_object(
      'ok', true,
      'titulo', e.titulo,
      'aberta', e.aberta,
      'grupos', (select coalesce(jsonb_agg(jsonb_build_object(
                    'id', g.id,
                    'nome', g.nome,
                    'repo', g.repo_url is not null,
                    'repo_em', g.repo_em,
                    'arquivos', (select coalesce(jsonb_agg(jsonb_build_object(
                                    'tipo', a.tipo, 'nome', a.nome,
                                    'tamanho', a.tamanho, 'em', a.criado_em)
                                    order by a.criado_em), '[]'::jsonb)
                                   from camp_arquivos a
                                  where a.grupo_id = g.id and a.completo))
                    order by g.nome), '[]'::jsonb)
                   from camp_grupos g where g.edicao_slug = e.slug))
      from camp_edicoes e where e.slug = p_edicao),
    jsonb_build_object('ok', false, 'erro', 'Edição não encontrada.'));
$$;

create or replace function camp_enviar_link(p_edicao text, p_grupo bigint, p_url text, p_por text)
returns jsonb language plpgsql security definer set search_path = public as $$
declare
  v_url text := trim(coalesce(p_url, ''));
  v_por text := trim(coalesce(p_por, ''));
begin
  if not exists (select 1 from camp_edicoes where slug = p_edicao and aberta) then
    return jsonb_build_object('ok', false, 'erro', 'A entrega está fechada.');
  end if;
  if length(v_por) < 2 or length(v_por) > 80 then
    return jsonb_build_object('ok', false, 'erro', 'Informe o nome de quem está enviando.');
  end if;
  if v_url !~* '^https?://[^\s]+$' or length(v_url) > 500 then
    return jsonb_build_object('ok', false, 'erro', 'Informe o endereço completo do repositório, começando por https://.');
  end if;
  update camp_grupos set repo_url = v_url, repo_por = v_por, repo_em = now()
   where id = p_grupo and edicao_slug = p_edicao;
  if not found then
    return jsonb_build_object('ok', false, 'erro', 'Grupo não encontrado.');
  end if;
  return jsonb_build_object('ok', true);
end $$;

create or replace function camp_upload_iniciar(
  p_edicao text, p_grupo bigint, p_tipo text, p_nome text,
  p_mime text, p_tamanho bigint, p_partes int, p_por text)
returns jsonb language plpgsql security definer set search_path = public as $$
declare
  v_nome text := trim(regexp_replace(coalesce(p_nome, ''), '[\\/:*?"<>|[:cntrl:]]', '_', 'g'));
  v_por  text := trim(coalesce(p_por, ''));
  v_id   uuid;
begin
  if not exists (select 1 from camp_edicoes where slug = p_edicao and aberta) then
    return jsonb_build_object('ok', false, 'erro', 'A entrega está fechada.');
  end if;
  if not exists (select 1 from camp_grupos where id = p_grupo and edicao_slug = p_edicao) then
    return jsonb_build_object('ok', false, 'erro', 'Grupo não encontrado.');
  end if;
  if length(v_por) < 2 or length(v_por) > 80 then
    return jsonb_build_object('ok', false, 'erro', 'Informe o nome de quem está enviando.');
  end if;
  if length(v_nome) < 3 or length(v_nome) > 150 or v_nome like '.%' then
    return jsonb_build_object('ok', false, 'erro', 'Nome de arquivo inválido.');
  end if;
  if not camp__extensao_ok(p_tipo, v_nome) then
    return jsonb_build_object('ok', false, 'erro', 'Este tipo de arquivo não é aceito neste campo.');
  end if;
  if p_tamanho is null or p_tamanho < 1 or p_tamanho > 104857600 then
    return jsonb_build_object('ok', false, 'erro', 'O arquivo precisa ter até 100 MB.');
  end if;
  if p_partes is distinct from ceil(p_tamanho / 1048576.0)::int then
    return jsonb_build_object('ok', false, 'erro', 'Divisão do arquivo inválida.');
  end if;

  -- Envios abandonados há mais de duas horas deixam de ocupar espaço.
  delete from camp_arquivos a using camp_grupos g
   where g.id = a.grupo_id and g.edicao_slug = p_edicao
     and not a.completo and a.criado_em < now() - interval '2 hours';

  if (select coalesce(sum(a.tamanho), 0) from camp_arquivos a
       where a.grupo_id = p_grupo and not (a.completo and a.tipo = p_tipo and a.nome = v_nome))
     + p_tamanho > 419430400 then
    return jsonb_build_object('ok', false, 'erro', 'O grupo atingiu o limite de 400 MB. Fale com o professor.');
  end if;
  if (select coalesce(sum(a.tamanho), 0) from camp_arquivos a
        join camp_grupos g on g.id = a.grupo_id where g.edicao_slug = p_edicao)
     + p_tamanho > 8589934592 then
    return jsonb_build_object('ok', false, 'erro', 'O espaço da edição acabou. Fale com o professor.');
  end if;

  insert into camp_arquivos (grupo_id, tipo, nome, mime, tamanho, partes, enviado_por)
  values (p_grupo, p_tipo, v_nome, left(coalesce(p_mime, ''), 120), p_tamanho, p_partes, v_por)
  returning id into v_id;
  return jsonb_build_object('ok', true, 'id', v_id);
end $$;

create or replace function camp_upload_parte(p_id uuid, p_n int, p_dados text)
returns jsonb language plpgsql security definer set search_path = public as $$
declare
  v_arq   camp_arquivos%rowtype;
  v_dados bytea;
begin
  select a.* into v_arq
    from camp_arquivos a
    join camp_grupos g  on g.id = a.grupo_id
    join camp_edicoes e on e.slug = g.edicao_slug
   where a.id = p_id and not a.completo and e.aberta;
  if not found then
    return jsonb_build_object('ok', false, 'erro', 'Envio não encontrado ou entrega fechada.');
  end if;
  if p_n is null or p_n < 0 or p_n >= v_arq.partes then
    return jsonb_build_object('ok', false, 'erro', 'Parte fora do intervalo.');
  end if;
  begin
    v_dados := decode(p_dados, 'base64');
  exception when others then
    return jsonb_build_object('ok', false, 'erro', 'Parte ilegível.');
  end;
  if length(v_dados) < 1 or length(v_dados) > 1048576 then
    return jsonb_build_object('ok', false, 'erro', 'Parte com tamanho inválido.');
  end if;
  insert into camp_partes (arquivo_id, n, dados) values (p_id, p_n, v_dados)
  on conflict (arquivo_id, n) do update set dados = excluded.dados;
  return jsonb_build_object('ok', true);
end $$;

create or replace function camp_upload_concluir(p_id uuid)
returns jsonb language plpgsql security definer set search_path = public as $$
declare
  v_arq   camp_arquivos%rowtype;
  v_n     int;
  v_bytes bigint;
begin
  select a.* into v_arq
    from camp_arquivos a
    join camp_grupos g  on g.id = a.grupo_id
    join camp_edicoes e on e.slug = g.edicao_slug
   where a.id = p_id and not a.completo and e.aberta;
  if not found then
    return jsonb_build_object('ok', false, 'erro', 'Envio não encontrado ou entrega fechada.');
  end if;
  select count(*), coalesce(sum(length(dados)), 0) into v_n, v_bytes
    from camp_partes where arquivo_id = p_id;
  if v_n <> v_arq.partes or v_bytes <> v_arq.tamanho then
    return jsonb_build_object('ok', false, 'erro', 'O arquivo chegou incompleto. Envie de novo.');
  end if;
  -- Reenvio com o mesmo nome substitui a versão anterior.
  delete from camp_arquivos
   where grupo_id = v_arq.grupo_id and tipo = v_arq.tipo and nome = v_arq.nome
     and completo and id <> p_id;
  update camp_arquivos set completo = true, criado_em = now() where id = p_id;
  return jsonb_build_object('ok', true);
end $$;

-- ---------------------------------------------------------------------
-- Professor
-- ---------------------------------------------------------------------

-- A recusa volta como dado, e não como exceção: uma exceção desfaria a
-- transação e, com ela, o registro da tentativa que alimenta o limite.
create or replace function camp_prof_entrar(p_edicao text, p_token text)
returns jsonb language plpgsql security definer set search_path = public as $$
declare
  v_hash   text;
  v_sessao uuid;
begin
  if (select count(*) from camp_tentativas
       where edicao_slug = p_edicao and not ok and em > now() - interval '5 minutes') >= 8 then
    return jsonb_build_object('ok', false, 'erro', 'Muitas tentativas. Aguarde cinco minutos.');
  end if;
  v_hash := encode(sha256(convert_to(trim(coalesce(p_token, '')), 'utf8')), 'hex');
  if not exists (select 1 from camp_edicoes where slug = p_edicao and token_hash = v_hash) then
    insert into camp_tentativas (edicao_slug, ok) values (left(coalesce(p_edicao, ''), 80), false);
    return jsonb_build_object('ok', false, 'erro', 'Token do professor inválido.');
  end if;
  insert into camp_tentativas (edicao_slug, ok) values (p_edicao, true);
  delete from camp_sessoes where criada_em < now() - interval '30 days';
  insert into camp_sessoes (edicao_slug) values (p_edicao) returning id into v_sessao;
  return jsonb_build_object('ok', true, 'sessao', v_sessao);
end $$;

create or replace function camp_prof_estado(p_edicao text, p_sessao uuid)
returns jsonb language plpgsql stable security definer set search_path = public as $$
begin
  if not camp__sessao_ok(p_edicao, p_sessao) then
    return jsonb_build_object('ok', false, 'sessao', false, 'erro', 'Sessão expirada. Entre de novo.');
  end if;
  return (
    select jsonb_build_object(
      'ok', true,
      'titulo', e.titulo,
      'aberta', e.aberta,
      'alunos', (select coalesce(jsonb_agg(jsonb_build_object(
                    'id', al.id, 'nome', al.nome, 'grupo_id', al.grupo_id) order by al.nome), '[]'::jsonb)
                   from camp_alunos al where al.edicao_slug = e.slug),
      'grupos', (select coalesce(jsonb_agg(jsonb_build_object(
                    'id', g.id, 'nome', g.nome,
                    'repo_url', g.repo_url, 'repo_por', g.repo_por, 'repo_em', g.repo_em,
                    'arquivos', (select coalesce(jsonb_agg(jsonb_build_object(
                                    'id', a.id, 'tipo', a.tipo, 'nome', a.nome, 'mime', a.mime,
                                    'tamanho', a.tamanho, 'partes', a.partes,
                                    'por', a.enviado_por, 'em', a.criado_em)
                                    order by a.tipo, a.criado_em), '[]'::jsonb)
                                   from camp_arquivos a
                                  where a.grupo_id = g.id and a.completo))
                    order by g.nome), '[]'::jsonb)
                   from camp_grupos g where g.edicao_slug = e.slug))
      from camp_edicoes e where e.slug = p_edicao);
end $$;

-- Ações do professor num único ponto de entrada:
--   abrir | fechar
--   alunos_adicionar  {"nomes": ["...", "..."]}
--   aluno_remover     {"id": 1}
--   alunos_limpar
--   grupo_criar       {"nome": "..."}
--   grupo_renomear    {"id": 1, "nome": "..."}
--   grupo_remover     {"id": 1}      apaga também as entregas do grupo
--   alocar            {"pares": [{"aluno": 1, "grupo": 2}, {"aluno": 3, "grupo": null}]}
--   repo_limpar       {"id": 1}
--   arquivo_remover   {"id": "uuid"}
create or replace function camp_prof_acao(p_edicao text, p_sessao uuid, p_acao text, p_dados jsonb default '{}'::jsonb)
returns jsonb language plpgsql security definer set search_path = public as $$
declare
  v_nome text := trim(coalesce(p_dados->>'nome', ''));
  v_n    int;
begin
  if not camp__sessao_ok(p_edicao, p_sessao) then
    return jsonb_build_object('ok', false, 'sessao', false, 'erro', 'Sessão expirada. Entre de novo.');
  end if;

  if p_acao in ('abrir', 'fechar') then
    update camp_edicoes set aberta = (p_acao = 'abrir') where slug = p_edicao;

  elsif p_acao = 'alunos_adicionar' then
    insert into camp_alunos (edicao_slug, nome)
    select distinct p_edicao, left(trim(regexp_replace(x, '\s+', ' ', 'g')), 120)
      from jsonb_array_elements_text(coalesce(p_dados->'nomes', '[]'::jsonb)) x
     where length(trim(x)) >= 2
    on conflict (edicao_slug, nome) do nothing;
    get diagnostics v_n = row_count;
    return jsonb_build_object('ok', true, 'incluidos', v_n);

  elsif p_acao = 'aluno_remover' then
    delete from camp_alunos where id = (p_dados->>'id')::bigint and edicao_slug = p_edicao;

  elsif p_acao = 'alunos_limpar' then
    delete from camp_alunos where edicao_slug = p_edicao;

  elsif p_acao = 'grupo_criar' then
    if length(v_nome) < 1 or length(v_nome) > 60 then
      return jsonb_build_object('ok', false, 'erro', 'Informe o nome do grupo.');
    end if;
    if exists (select 1 from camp_grupos where edicao_slug = p_edicao and nome = v_nome) then
      return jsonb_build_object('ok', false, 'erro', 'Já existe um grupo com esse nome.');
    end if;
    insert into camp_grupos (edicao_slug, nome) values (p_edicao, v_nome);

  elsif p_acao = 'grupo_renomear' then
    if length(v_nome) < 1 or length(v_nome) > 60 then
      return jsonb_build_object('ok', false, 'erro', 'Informe o nome do grupo.');
    end if;
    if exists (select 1 from camp_grupos where edicao_slug = p_edicao and nome = v_nome
                                           and id <> (p_dados->>'id')::bigint) then
      return jsonb_build_object('ok', false, 'erro', 'Já existe um grupo com esse nome.');
    end if;
    update camp_grupos set nome = v_nome where id = (p_dados->>'id')::bigint and edicao_slug = p_edicao;

  elsif p_acao = 'grupo_remover' then
    delete from camp_grupos where id = (p_dados->>'id')::bigint and edicao_slug = p_edicao;

  elsif p_acao = 'alocar' then
    update camp_alunos al
       set grupo_id = g.id
      from jsonb_array_elements(coalesce(p_dados->'pares', '[]'::jsonb)) par
      left join camp_grupos g
        on g.id = nullif(par->>'grupo', '')::bigint and g.edicao_slug = p_edicao
     where al.id = (par->>'aluno')::bigint and al.edicao_slug = p_edicao;

  elsif p_acao = 'repo_limpar' then
    update camp_grupos set repo_url = null, repo_por = null, repo_em = null
     where id = (p_dados->>'id')::bigint and edicao_slug = p_edicao;

  elsif p_acao = 'arquivo_remover' then
    delete from camp_arquivos a using camp_grupos g
     where a.id = (p_dados->>'id')::uuid and g.id = a.grupo_id and g.edicao_slug = p_edicao;

  else
    return jsonb_build_object('ok', false, 'erro', 'Ação desconhecida.');
  end if;

  return jsonb_build_object('ok', true);
end $$;

create or replace function camp_prof_parte(p_edicao text, p_sessao uuid, p_arquivo uuid, p_n int)
returns jsonb language plpgsql stable security definer set search_path = public as $$
declare
  v_dados bytea;
begin
  if not camp__sessao_ok(p_edicao, p_sessao) then
    return jsonb_build_object('ok', false, 'sessao', false, 'erro', 'Sessão expirada. Entre de novo.');
  end if;
  select p.dados into v_dados
    from camp_partes p
    join camp_arquivos a on a.id = p.arquivo_id
    join camp_grupos g   on g.id = a.grupo_id
   where p.arquivo_id = p_arquivo and p.n = p_n and g.edicao_slug = p_edicao;
  if not found then
    return jsonb_build_object('ok', false, 'erro', 'Parte não encontrada.');
  end if;
  return jsonb_build_object('ok', true, 'dados', translate(encode(v_dados, 'base64'), E'\n', ''));
end $$;

-- ---------------------------------------------------------------------
-- Permissões
-- ---------------------------------------------------------------------
revoke all on function camp__extensao_ok(text,text)  from public, anon, authenticated;
revoke all on function camp__sessao_ok(text,uuid)    from public, anon, authenticated;

revoke all on function camp_estado(text)                                        from public;
revoke all on function camp_enviar_link(text,bigint,text,text)                  from public;
revoke all on function camp_upload_iniciar(text,bigint,text,text,text,bigint,int,text) from public;
revoke all on function camp_upload_parte(uuid,int,text)                         from public;
revoke all on function camp_upload_concluir(uuid)                               from public;
revoke all on function camp_prof_entrar(text,text)                              from public;
revoke all on function camp_prof_estado(text,uuid)                              from public;
revoke all on function camp_prof_acao(text,uuid,text,jsonb)                     from public;
revoke all on function camp_prof_parte(text,uuid,uuid,int)                      from public;

grant execute on function camp_estado(text)                                        to anon, authenticated;
grant execute on function camp_enviar_link(text,bigint,text,text)                  to anon, authenticated;
grant execute on function camp_upload_iniciar(text,bigint,text,text,text,bigint,int,text) to anon, authenticated;
grant execute on function camp_upload_parte(uuid,int,text)                         to anon, authenticated;
grant execute on function camp_upload_concluir(uuid)                               to anon, authenticated;
grant execute on function camp_prof_entrar(text,text)                              to anon, authenticated;
grant execute on function camp_prof_estado(text,uuid)                              to anon, authenticated;
grant execute on function camp_prof_acao(text,uuid,text,jsonb)                     to anon, authenticated;
grant execute on function camp_prof_parte(text,uuid,uuid,int)                      to anon, authenticated;

commit;

notify pgrst, 'reload schema';

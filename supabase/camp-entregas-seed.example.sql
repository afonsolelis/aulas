-- Modelo do arquivo privado que cria uma edição do Inteli Camp na entrega
-- de trabalhos. Copie para supabase/private/camp-entregas-<edição>.sql
-- (pasta ignorada pelo git), troque o slug, o título e o token, e aplique
-- depois de supabase/camp-entregas.sql.
--
-- O token fica só no arquivo privado. O banco guarda o hash SHA-256.

insert into camp_edicoes (slug, titulo, token_hash)
values (
  'inteli-camp-AAAA-MM',
  'Inteli Camp · Mês de AAAA',
  encode(sha256(convert_to('TOKEN-DO-PROFESSOR', 'utf8')), 'hex')
)
on conflict (slug) do update
  set titulo = excluded.titulo, token_hash = excluded.token_hash;

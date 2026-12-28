-- Gatolândia: contas com nome de usuário e senha (sem e-mail)
-- Cole tudo no Supabase: SQL Editor > New query > Run. Pode rodar de novo sem problema.
-- Antes, ligue: Authentication > Sign In / Providers > "Allow anonymous sign-ins".

create extension if not exists pgcrypto with schema extensions;

-- versão antiga (com e-mail) não é mais usada
drop function if exists public.delete_my_account();
drop table if exists public.saves;

create table if not exists public.accounts (
  id uuid primary key default gen_random_uuid(),
  username text not null,
  uname_key text generated always as (lower(username)) stored unique,
  pw text not null,                                   -- senha embaralhada com bcrypt
  owner uuid unique references auth.users(id) on delete set null,  -- sessão que está usando a conta agora
  data jsonb not null default '{}'::jsonb,            -- progresso do jogo
  updated_at timestamptz not null default now(),
  created_at timestamptz not null default now(),
  fails int not null default 0,
  locked_until timestamptz,
  constraint usuario_valido check (username ~ '^[A-Za-z0-9_]{3,14}$'),
  constraint tamanho_save check (octet_length(data::text) < 300000)
);

-- ninguém mexe na tabela direto: só pelas funções abaixo
alter table public.accounts enable row level security;
revoke all on public.accounts from anon, authenticated;

create or replace function public.acc_register(u text, p text)
returns jsonb language plpgsql security definer set search_path = '' as $$
begin
  if auth.uid() is null then return jsonb_build_object('error','sem_sessao'); end if;
  if u is null or u !~ '^[A-Za-z0-9_]{3,14}$' then return jsonb_build_object('error','usuario_invalido'); end if;
  if p is null or length(p) < 6 or length(p) > 72 then return jsonb_build_object('error','senha_curta'); end if;
  if exists (select 1 from public.accounts where uname_key = lower(u)) then return jsonb_build_object('error','usuario_existe'); end if;
  update public.accounts set owner = null where owner = auth.uid();
  insert into public.accounts(username, pw, owner) values (u, extensions.crypt(p, extensions.gen_salt('bf', 8)), auth.uid());
  return jsonb_build_object('username', u, 'data', '{}'::jsonb);
exception when unique_violation then
  return jsonb_build_object('error','usuario_existe');
end $$;

create or replace function public.acc_login(u text, p text)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare a public.accounts;
begin
  if auth.uid() is null then return jsonb_build_object('error','sem_sessao'); end if;
  select * into a from public.accounts where uname_key = lower(coalesce(u,''));
  if not found then return jsonb_build_object('error','login_invalido'); end if;
  if a.locked_until is not null and a.locked_until > now() then return jsonb_build_object('error','bloqueado'); end if;
  if a.pw = extensions.crypt(coalesce(p,''), a.pw) then
    update public.accounts set owner = null where owner = auth.uid() and id <> a.id;
    update public.accounts set owner = auth.uid(), fails = 0, locked_until = null where id = a.id;
    return jsonb_build_object('username', a.username, 'data', a.data);
  end if;
  update public.accounts set fails = fails + 1,
    locked_until = case when fails + 1 >= 8 then now() + interval '5 minutes' else locked_until end
  where id = a.id;
  -- depois de travar, começa a contar de novo
  update public.accounts set fails = 0 where id = a.id and fails >= 8;
  return jsonb_build_object('error','login_invalido');
end $$;

create or replace function public.acc_me()
returns jsonb language sql security definer set search_path = '' as $$
  select jsonb_build_object('username', username, 'data', data) from public.accounts where owner = auth.uid()
$$;

create or replace function public.acc_save(d jsonb)
returns boolean language plpgsql security definer set search_path = '' as $$
begin
  if auth.uid() is null or d is null or jsonb_typeof(d) <> 'object' then return false; end if;
  update public.accounts set data = d, updated_at = now() where owner = auth.uid();
  return found;
end $$;

create or replace function public.acc_logout()
returns void language sql security definer set search_path = '' as $$
  update public.accounts set owner = null where owner = auth.uid()
$$;

-- "Apagar minha conta" (a Google Play exige essa opção dentro do app)
create or replace function public.acc_delete()
returns boolean language plpgsql security definer set search_path = '' as $$
begin
  if auth.uid() is null then return false; end if;
  delete from public.accounts where owner = auth.uid();
  delete from auth.users where id = auth.uid() and is_anonymous;
  return true;
end $$;

revoke execute on function public.acc_register(text,text), public.acc_login(text,text), public.acc_me(), public.acc_save(jsonb), public.acc_logout(), public.acc_delete() from public, anon;
grant execute on function public.acc_register(text,text), public.acc_login(text,text), public.acc_me(), public.acc_save(jsonb), public.acc_logout(), public.acc_delete() to authenticated;

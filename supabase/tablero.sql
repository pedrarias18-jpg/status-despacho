-- Tabla compartida del tablero: una fila por tipo de dato (zeus, tms, neg, inv, alias).
-- Ejecutar una vez en el SQL Editor del proyecto Supabase.
create table if not exists public.tablero (
  clave text primary key check (clave in ('zeus','tms','neg','inv','alias')),
  valor jsonb not null default '{}'::jsonb,
  por text,
  actualizado timestamptz not null default now()
);

alter table public.tablero enable row level security;

-- Cualquiera con la web puede leer y escribir (no hay inicio de sesión).
drop policy if exists "leer tablero" on public.tablero;
create policy "leer tablero" on public.tablero for select to anon, authenticated using (true);
drop policy if exists "crear tablero" on public.tablero;
create policy "crear tablero" on public.tablero for insert to anon, authenticated with check (true);
drop policy if exists "editar tablero" on public.tablero;
create policy "editar tablero" on public.tablero for update to anon, authenticated using (true) with check (true);

-- Cambios parciales (negocios por placa, inventario) sin pisar lo que otro usuario guardó a la vez.
create or replace function public.parchar(p_clave text, p_set jsonb, p_quitar text[], p_por text)
returns void
language sql
security invoker
set search_path = ''
as $$
  insert into public.tablero (clave, valor, por)
  values (p_clave, coalesce(p_set, '{}'::jsonb), p_por)
  on conflict (clave) do update
    set valor = (public.tablero.valor - coalesce(p_quitar, '{}'::text[])) || coalesce(p_set, '{}'::jsonb),
        por = p_por,
        actualizado = now();
$$;
grant execute on function public.parchar(text, jsonb, text[], text) to anon, authenticated;

-- Avisos en tiempo real
do $$ begin
  alter publication supabase_realtime add table public.tablero;
exception when duplicate_object then null; end $$;

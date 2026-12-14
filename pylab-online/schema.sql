-- PyLab versi online — skema database Supabase (PostgreSQL)
-- Jalankan sekali: Supabase Dashboard → SQL Editor → New query → tempel semua → Run.
-- Aman dijalankan ulang (IF NOT EXISTS).

create table if not exists settings (
  key   text primary key,
  value text not null
);

create table if not exists siswa (
  id      text primary key,
  nis     text,
  nama    text not null,
  kelas   text not null,
  tingkat text
);
create index if not exists siswa_kelas_idx on siswa (kelas);

create table if not exists submissions (
  id          bigint generated always as identity primary key,
  exam_id     text not null,
  siswa_id    text not null,
  nis         text,
  nama        text,
  kelas       text,
  code        text,
  explain     text,
  evidence    text,
  result      text,
  override    text,
  note        text,
  meta        text,
  score       double precision,
  attempts    integer default 1,
  token       text unique,
  ip          text,
  device      text,
  created_at  double precision,
  updated_at  double precision,
  unique (exam_id, siswa_id)
);
create index if not exists submissions_kelas_idx on submissions (exam_id, kelas);

create table if not exists attempts (
  id            bigint generated always as identity primary key,
  submission_id bigint references submissions (id) on delete cascade,
  code          text,
  explain       text,
  score         double precision,
  ip            text,
  device        text,
  created_at    double precision
);
create index if not exists attempts_sub_idx on attempts (submission_id);

create table if not exists login_fails (
  ip    text primary key,
  count integer,
  ts    double precision
);

-- Keamanan: aktifkan RLS tanpa kebijakan apa pun, sehingga kunci publik (anon) TIDAK bisa membaca/menulis.
-- Hanya fungsi server (memakai service key) yang dapat mengakses data.
alter table settings     enable row level security;
alter table siswa        enable row level security;
alter table submissions  enable row level security;
alter table attempts     enable row level security;
alter table login_fails  enable row level security;

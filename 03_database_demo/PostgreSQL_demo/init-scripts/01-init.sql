-- ./init-scripts/01-init.sql
-- 容器第一次啟動（postgres_data 還不存在）時自動執行

CREATE TABLE songs (
    id SERIAL PRIMARY KEY,
    title VARCHAR(100),
    artist VARCHAR(100),
    duration_seconds INT
);

INSERT INTO songs (title, artist, duration_seconds)
VALUES
('Yesterday', 'The Beatles', 125),
('Billie Jean', 'Michael Jackson', 294),
('Smells Like Teen Spirit', 'Nirvana', 301);

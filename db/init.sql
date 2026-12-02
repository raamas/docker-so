CREATE TABLE IF NOT EXISTS integrantes (
  id SERIAL PRIMARY KEY,
  nombre VARCHAR(100) NOT NULL
);
INSERT INTO integrantes (nombre) VALUES ('Omar Riascos'), ('Manuel Ortiz'), ('Juan Cataño');

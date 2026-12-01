const express = require('express');
const { Pool } = require('pg');
const app = express();

const pool = new Pool({
  host: process.env.DB_HOST,
  user: process.env.POSTGRES_USER,
  password: process.env.POSTGRES_PASSWORD,
  database: process.env.POSTGRES_DB,
  port: 5432,
});

app.get('/', (req, res) => res.json({ mensaje: 'API funcionando', fecha: new Date() }));

app.get('/integrantes', async (req, res) => {
  try {
    const r = await pool.query('SELECT * FROM integrantes');
    res.json(r.rows);
  } catch (e) {
    res.status(500).json({ error: e.message });
  }
});

app.listen(3000, () => console.log('API en puerto 3000'));

-- 1. Crear la tabla de álbumes

CREATE TABLE albums (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    titulo VARCHAR(255) NOT NULL,
    artista VARCHAR(255) NOT NULL,
    anio INTEGER NOT NULL,
    genero VARCHAR(100) NOT NULL,
    portada_url TEXT
);

-- 2. Crear la tabla de formatos

CREATE TABLE formatos (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL UNIQUE,
    descripcion TEXT
);

-- 3. Crear la tabla intermedia de ediciones

CREATE TABLE ediciones (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    album_id INTEGER NOT NULL,
    formato_id INTEGER NOT NULL,
    precio NUMERIC(10,2) NOT NULL CHECK (precio >= 0),
    stock INTEGER NOT NULL CHECK (stock >= 0),

    FOREIGN KEY (album_id) REFERENCES albums(id)
        ON DELETE CASCADE,

    FOREIGN KEY (formato_id) REFERENCES formatos(id)
        ON DELETE CASCADE,

    UNIQUE (album_id, formato_id)
);

-- 4. Activar RLS en las tres tablas

ALTER TABLE albums ENABLE ROW LEVEL SECURITY;
ALTER TABLE formatos ENABLE ROW LEVEL SECURITY;
ALTER TABLE ediciones ENABLE ROW LEVEL SECURITY;

-- 5. Insertar los tres formatos

INSERT INTO formatos (nombre, descripcion)
VALUES
    ('Vinilo', 'Disco de vinilo de reproducción analógica'),
    ('CD', 'Disco compacto de audio digital'),
    ('Casete', 'Cinta magnética de audio');

-- 6. Insertar los diez álbumes

INSERT INTO albums (titulo, artista, anio, genero)
VALUES
    ('Abbey Road', 'The Beatles', 1969, 'Rock'),
    ('Let It Be', 'The Beatles', 1970, 'Rock'),
    ('All Things Must Pass', 'George Harrison', 1970, 'Rock'),
    ('Hey Jude', 'The Beatles', 1970, 'Rock'),
    ('Imagine', 'John Lennon', 1971, 'Rock'),
    ('Ram', 'Paul and Linda McCartney', 1971, 'Rock'),
    ('No Dice', 'Badfinger', 1970, 'Rock'),
    ('Post Card', 'Mary Hopkin', 1969, 'Pop'),
    ('James Taylor', 'James Taylor', 1968, 'Folk'),
    ('Encouraging Words', 'Billy Preston', 1970, 'Soul');

-- 7. Insertar las quince ediciones
-- Formatos: 1 = Vinilo, 2 = CD, 3 = Casete

INSERT INTO ediciones (album_id, formato_id, precio, stock)
VALUES
    (1, 1, 29.99, 15),
    (1, 2, 14.99, 20),
    (1, 3, 9.99, 0),
    (2, 1, 24.99, 12),
    (2, 2, 12.99, 18),
    (3, 1, 34.99, 8),
    (3, 2, 19.99, 10),
    (4, 1, 19.99, 0),
    (5, 1, 27.99, 14),
    (5, 3, 8.99, 5),
    (6, 2, 15.99, 9),
    (7, 1, 22.99, 7),
    (8, 3, 10.99, 6),
    (9, 2, 13.99, 11),
    (10, 1, 25.99, 4);

-- 8. Consultar las ediciones relacionando las tres tablas

SELECT
    albums.titulo,
    albums.artista,
    formatos.nombre AS formato,
    ediciones.precio,
    ediciones.stock
FROM ediciones
JOIN albums ON ediciones.album_id = albums.id
JOIN formatos ON ediciones.formato_id = formatos.id
ORDER BY albums.id, formatos.id;
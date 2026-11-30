-- Migration: komponen penilaian nilai mahasiswa
-- Jalankan pada database siakad yang sudah ada.
-- Bobot default: Kehadiran 10%, Tugas 20%, UTS 30%, UAS 40%.

USE siakad;

CREATE TABLE IF NOT EXISTS komponen_penilaian (
    komponen_id   INT UNSIGNED NOT NULL AUTO_INCREMENT,
    mk_id         INT UNSIGNED NOT NULL,
    nama_komponen VARCHAR(80) NOT NULL,
    bobot         DECIMAL(5,2) NOT NULL,
    urutan        TINYINT UNSIGNED NOT NULL DEFAULT 1,
    is_aktif      BOOLEAN NOT NULL DEFAULT TRUE,
    PRIMARY KEY (komponen_id),
    UNIQUE KEY uq_komponen_mk_nama (mk_id, nama_komponen),
    KEY idx_komponen_mk (mk_id),
    CONSTRAINT fk_komponen_mk
        FOREIGN KEY (mk_id) REFERENCES mata_kuliah (mk_id)
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT chk_komponen_bobot
        CHECK (bobot > 0 AND bobot <= 100)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS nilai_komponen (
    nilai_komponen_id INT UNSIGNED NOT NULL AUTO_INCREMENT,
    nilai_id          INT UNSIGNED NOT NULL,
    komponen_id       INT UNSIGNED NOT NULL,
    nilai             DECIMAL(5,2) NOT NULL,
    PRIMARY KEY (nilai_komponen_id),
    UNIQUE KEY uq_nilai_komponen (nilai_id, komponen_id),
    KEY idx_nilai_komponen_komponen (komponen_id),
    CONSTRAINT fk_nilai_komponen_nilai
        FOREIGN KEY (nilai_id) REFERENCES nilai_mahasiswa (nilai_id)
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_nilai_komponen_master
        FOREIGN KEY (komponen_id) REFERENCES komponen_penilaian (komponen_id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT chk_nilai_komponen_rentang
        CHECK (nilai BETWEEN 0 AND 100)
) ENGINE=InnoDB;

INSERT IGNORE INTO komponen_penilaian
    (mk_id, nama_komponen, bobot, urutan)
SELECT mk_id, 'Kehadiran', 10.00, 1 FROM mata_kuliah;

INSERT IGNORE INTO komponen_penilaian
    (mk_id, nama_komponen, bobot, urutan)
SELECT mk_id, 'Tugas', 20.00, 2 FROM mata_kuliah;

INSERT IGNORE INTO komponen_penilaian
    (mk_id, nama_komponen, bobot, urutan)
SELECT mk_id, 'UTS', 30.00, 3 FROM mata_kuliah;

INSERT IGNORE INTO komponen_penilaian
    (mk_id, nama_komponen, bobot, urutan)
SELECT mk_id, 'UAS', 40.00, 4 FROM mata_kuliah;

-- Nilai lama tetap dipertahankan sebagai nilai akhir.
-- Agar data lama tetap memiliki rincian, nilai akhir lama dipakai
-- sebagai nilai setiap komponen. Data baru akan dihitung dari input
-- masing-masing komponen.
INSERT IGNORE INTO nilai_komponen (nilai_id, komponen_id, nilai)
SELECT nm.nilai_id, kp.komponen_id, nm.nilai_angka
FROM nilai_mahasiswa nm
JOIN komponen_penilaian kp ON kp.mk_id = nm.mk_id
WHERE nm.is_final = TRUE;

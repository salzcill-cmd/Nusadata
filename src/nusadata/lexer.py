"""
NUSADATA Lexer — Tokenizer

Modul ini bertanggung jawab untuk mengubah source code NUSADATA (.nds)
menjadi aliran token yang dapat diproses oleh parser.

Pipeline transpilasi:
    Source Code (.nds) → [Lexer] → Tokens → [Parser] → AST → [Codegen] → Python
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from enum import Enum, auto
from pathlib import Path


class TokenType(Enum):
    """Tipe token yang dikenali oleh NUSADATA."""

    # === Keyword Inti ===
    PUNYA = auto()          # Variabel declaration: punya
    KONSTANTA = auto()      # Constant: konstanta
    AKSI = auto()           # Function: aksi
    BENTUK = auto()         # Class: bentuk
    DARI = auto()           # from/dari
    SAMPAI = auto()         # to/sampai
    STEP = auto()           # step

    # === Keyword Kondisi ===
    KALO = auto()           # if
    KALO_GAK = auto()       # else
    ATAU_KALO = auto()      # elif

    # === Keyword Loop ===
    ULANG = auto()          # loop
    SETIAP = auto()         # for each
    DALAM = auto()          # in
    STOP = auto()           # break
    LANJUT = auto()         # continue

    # === Keyword Fungsi ===
    BALIKIN = auto()        # return

    # === Keyword Data I/O ===
    MASUKIN = auto()        # import/read data
    KELUARIN = auto()       # export data
    SIMPEN = auto()         # save
    BUKA = auto()           # load/open
    AMBIL = auto()          # fetch from API
    KIRIM = auto()          # send to API
    PAKAI = auto()          # pakai (used in visualization options)

    # === Keyword Operasi Data ===
    SARING = auto()         # filter
    URUTIN = auto()         # sort
    KELOMPOKIN = auto()     # group by
    GABUNGIN = auto()       # merge
    PISAHIN = auto()        # split
    ANALISISIN = auto()     # analyze
    RANGKUM = auto()        # aggregate
    PUTAR = auto()          # pivot
    LELEH = auto()          # melt

    # === Keyword Visualisasi ===
    GAMBARRIN = auto()      # visualize/plot

    # === Keyword ML ===
    LATIHIN = auto()        # train model
    TEBABAKIN = auto()      # predict

    # === Keyword Cleaning ===
    BERSIHIN = auto()       # clean data
    YANG_KOSONG = auto()    # missing values
    YANG_DUPLIKAT = auto()  # duplicates

    # === Keyword Database ===
    SAMBUNG = auto()        # connect
    TANYA = auto()          # query database
    TAMPILIN = auto()       # print/tampil output
    PUTUS = auto()          # disconnect

    # === Keyword Boolean & Null ===
    BENER = auto()          # True
    SALAH = auto()          # False
    KOSONG = auto()         # Null/None

    # === Keyword Error Handling ===
    COBA = auto()           # try
    TANGKAP = auto()        # catch
    AKHIRNYA = auto()       # finally
    LEMPAR = auto()         # raise

    # === Keyword Lainnya ===
    PAKE = auto()           # import module
    PAKE_PYTHON = auto()    # import Python module
    SEBAGAI = auto()        # as (alias)

    # === Keyword Lanjutan (Upgrade v2) ===
    UNTUK = auto()          # untuk (list comprehension)
    PASTIKAN = auto()       # assert/validasi
    CATAT = auto()          # logging
    COCOKKAN = auto()       # match/case
    JENIS = auto()          # jenis (type)
    SECARA = auto()         # secara (modifier)
    PAKAI_CTX = auto()      # context manager
    SEBAGAI_CTX = auto()    # as (context)
    HASILKAN = auto()       # yield (generator)
    APA_AJA = auto()        # wildcard _
    BERUBAH = auto()        # mutable flag
    MATI = auto()            # freeze/unmutable flag
    HIDUP = auto()          # active/enable
    SEMUA = auto()          # all
    ADA = auto()            # exists
    APA = auto()            # what/any
    GLOBAL = auto()         # global variable
    NONLOKAL = auto()       # nonlocal variable

    # === Keyword V4.0.0 — Sugar Syntax ===
    TUNGGU = auto()        # sleep: tunggu 2
    KELUAR = auto()        # exit: keluar
    TUKAR = auto()         # swap: tukar a dan b
    KALI = auto()          # times: ulang5 kali
    CETAK = auto()         # alias tampilin
    HAPUS = auto()         # alias buang/remove
    SIMPAN = auto()        # alias simpan (save)
    CEK = auto()           # check type: cek tipe expr

    # === Keyword V4.0.0 — Nusantara Builtins ===
    TERBILANG = auto()     # number to words
    RUPIAH_FMT = auto()    # format rupiah
    TANGGAL_SKR = auto()   # tanggal_sekarang
    HARI_INI = auto()      # hari_ini
    BULAN_INI = auto()     # bulan_ini
    WAKTU_SKR = auto()     # waktu_sekarang
    SAPAAN = auto()        # sapaan (greeting)
    ACAK = auto()          # angka_acak
    PROVINSI = auto()      # list provinsi Indonesia
    GABUNG_TEKS = auto()   # gabungkan strings (join)
    PISAH_TEKS = auto()    # split string

    # === Keyword V5.0.0 — Lebih Natural ===
    JIKA = auto()          # jika (if) — natural alternative
    MAKA = auto()          # maka (then) — for one-liner if
    SELAMA = auto()        # selama (while) — natural alternative
    TIDAK = auto()         # tidak (not) — natural alternative for bukan
    LEBIH_BESAR = auto()   # lebih_besar_dari
    LEBIH_KECIL = auto()   # lebih_kecil_dari
    SAMA_DENGAN = auto()   # sama_dengan
    BERBEDA = auto()       # berbeda_dengan (!=)
    ADA_DI = auto()        # ada_di (in operator)
    TIDAK_ADA_DI = auto()  # tidak_ada_di (not in)

    # === Keyword V5.0.0 — Lebih Nusantara ===
    HARI_LIBUR = auto()    # hari_libur — Indonesian holidays
    PROVINSI_DETAIL = auto() # provinsi_detail — detailed province info
    FORMAT_INDO = auto()   # format_indo — Indonesian number format
    BULAN_INDO = auto()    # bulan_indo — month names in Indonesian
    HARI_INDO = auto()     # hari_indo — day names in Indonesian
    ANGKA_ROMAWI = auto()  # angka_romawi — Roman numerals
    PENCARIAN = auto()     # pencarian — search in text/list
    HITUNG = auto()        # hitung — count occurrences
    GABUNG = auto()        # gabung — merge/combine
    BALIK = auto()         # balik — reverse
    POTONG = auto()        # potong — trim/slice
    UBAH = auto()          # ubah — change/modify
    MENGANDUNG = auto()    # mengandung — contains
    DIMULAI = auto()       # dimulai — starts with
    DIAKHIRI = auto()      # diakhiri — ends with
    KECILKAN = auto()      # kecilkan — lowercase
    BESARKAN = auto()      # besarkan — uppercase

    # === Keyword V6.0.0 — Lebih Mudah ===
    SELESAI = auto()       # selesai — end program
    MULAI = auto()         # mulai — begin section
    BERHENTI = auto()      # berhenti — break alternative
    ULANGI = auto()        # ulangi — repeat alternative
    MASUKAN = auto()       # masukan — input
    TUNGGU_INPUT = auto()  # tunggu_input — wait for input

    # === Keyword V6.0.0 — Lebih Natural ===
    JIKA_SEMUA = auto()    # jika_semua — if all conditions
    JIKA_ADA = auto()      # jika_ada — if any condition
    APA_BENAR = auto()     # apa_benar — assert/validate
    PASTIKAN_ADA = auto()  # pastikan_ada — ensure exists

    # === Keyword V6.0.0 — Lebih Nusantara ===
    PULAU = auto()         # pulau — list of Indonesian islands
    SUKU = auto()          # suku — ethnic groups
    BAHASA_DAERAH = auto() # bahasa_daerah — regional languages
    MAKANAN_KHAS = auto()  # makanan_khas — traditional foods
    SENJATA = auto()       # senjata_tradisional — traditional weapons
    TARIAN = auto()        # tarian — traditional dances
    BUDAYA = auto()        # budaya — cultural data
    LAGU_DAERAH = auto()   # lagu_daerah — regional songs

    # === Keyword V6.0.0 — Math Operations ===
    PANGKAT = auto()       # pangkat — power
    AKAR = auto()          # akar — square root
    MODULO_KW = auto()     # modulo — modulo
    MUTLAK = auto()        # mutlak — absolute value
    BULATKAN = auto()      # bulatkan — round number
    MAKSIMUM = auto()      # maksimum — max
    MINIMUM = auto()      # minimum — min

    # === Keyword V6.0.0 — List Operations ===
    URUTKAN = auto()       # urutkan — sort
    ACAK_ACAKAN = auto()   # acak_acakan — shuffle
    HAPUS_DUPLIKAT = auto() # hapus_duplikat — remove duplicates
    GABUNGKAN = auto()     # gabungkan — flatten/merge
    SISIPKAN = auto()      # sisipkan — insert at position
    HITUNG_ELEMEN = auto() # hitung_elemen — count elements

    # === Keyword V6.0.0 — String Operations ===
    POTONGAN = auto()      # potongan — substring
    GANTI_SEMUA = auto()   # ganti_semua — replace all
    MULAI_DENGAN = auto()  # mulai_dengan — starts with
    AKHIRI_DENGAN = auto() # akhiri_dengan — ends with

    # === Keyword V7.0.0 — Ekspresif ===
    PIPE = auto()           # |> — pipe operator
    DARI_RANGE = auto()     # untuk i dari 1 sampai 10: — for range
    LAINNYA = auto()        # lainnya — else/alternative

    # === Keyword V7.0.0 — Lebih Nusantara ===
    MATA_UANG = auto()      # mata_uang — world currencies
    PAHLAWAN = auto()       # pahlawan — national heroes
    TOKOH_BANGSA = auto()   # tokoh_bangsa — important figures
    BAHASA_PEMROGRAMAN = auto()  # bahasa_pemrograman — programming languages
    PULAU_NUSANTARA = auto() # pulau_nusantara — islands with details
    PROVINSI_LENGKAP = auto() # provinsi_lengkap — provinces with details
    SUKU_BANGSA = auto()   # suku_bangsa — ethnic groups
    TARIAN_TRADISIONAL = auto() # tarian_tradisional — traditional dances
    MAKANAN_NUSANTARA = auto()  # makanan_nusantara — traditional foods

    # === Keyword V7.0.0 — Math Lanjutan ===
    LOGARITMA = auto()      # logaritma — log
    SIN = auto()            # sin
    COS = auto()            # cos
    TAN = auto()            # tan
    TAKHINGGA = auto()      # tak_hingga — infinity

    # === Keyword V7.0.0 — File I/O ===
    BACA_FILE = auto()      # baca_file — read file
    TULIS_FILE = auto()     # tulis_file — write file

    # === Keyword V7.0.0 — Regex ===
    COCOK_REGULER = auto()  # cocok_reguler — regex match
    CARI_REGULER = auto()   # cari_reguler — regex search

    # === Keyword V8.0.0 — Data Geografi ===
    GUNUNG = auto()          # gunung — mountains
    SUNGAI = auto()          # sungai — rivers
    DANAU = auto()           # danau — lakes
    PANTAI = auto()          # pantai — beaches
    TAMAN_NASIONAL = auto()  # taman_nasional — national parks

    # === Keyword V8.0.0 — Data Sejarah ===
    KERAJAAN = auto()        # kerajaan — historical kingdoms
    PENEMUAN = auto()        # penemuan — inventions

    # === Keyword V8.0.0 — Data Ekonomi ===
    UNIVERSITAS = auto()     # universitas — universities
    LIGA = auto()            # liga — football league
    MASKAPAI = auto()        # maskapai — airlines
    EKSPOR = auto()          # ekspor — exports

    # === Keyword V8.0.0 — Data Alam ===
    FLORA = auto()           # flora — endemic plants
    FAUNA = auto()           # fauna — endemic animals

    # === Keyword V8.0.0 — Data Processing ===
    FILTER_DATA = auto()     # filter_data(data, key, value)
    SORT_DATA = auto()       # sort_data(data, key)
    GROUP_DATA = auto()      # group_data(data, key)
    STATISTIK = auto()       # statistik(data)
    FORMAT_TABEL = auto()    # format_tabel(data)
    CARI_DATA = auto()       # cari_data(data, query)
    GABUNG_DATA = auto()     # gabung_data(d1, d2)

    # === Keyword V8.5.0 — Data Tambahan Geografi & Budaya ===
    KOTA_BESAR = auto()       # kota_besar — major cities
    ALAT_MUSIK = auto()       # alat_musik — traditional instruments
    KAIN_TRADISIONAL = auto() # kain_tradisional — traditional fabrics
    UPACARA_ADAT = auto()     # upacara_adat — traditional ceremonies
    TOKOH_PEWAYANGAN = auto() # tokoh_pewayangan — wayang characters
    CANDI = auto()            # candi — famous temples
    ARSITEKTUR = auto()       # arsitektur — traditional architecture

    # === Keyword V8.5.0 — Data Alam ===
    TUMBUHAN_OBAT = auto()    # tumbuhan_obat — medicinal plants
    BUNGA = auto()            # bunga — flowers
    BUAH = auto()             # buah — fruits
    SAYUR = auto()            # sayur — vegetables
    IKAN = auto()             # ikan — fish
    BURUNG = auto()           # burung — birds
    REPTIL = auto()           # reptil — reptiles
    SERANGGA = auto()         # serangga — insects

    # === Keyword V8.5.0 — Data Ekonomi & Bisnis ===
    STARTUP = auto()          # startup — Indonesian startups
    BUMN = auto()             # bumn — state-owned enterprises
    MEREK = auto()            # merek — Indonesian brands

    # === Keyword V8.5.0 — Data Kebudayaan ===
    FILM = auto()             # film — Indonesian films
    LAGU_NASIONAL = auto()    # lagu_nasional — national songs
    PUISI = auto()            # puisi — poems
    SASTRA = auto()           # sastra — literature
    SENI_RUPA = auto()        # seni_rupa — visual arts
    MUSIK_INDO = auto()       # musik_indo — Indonesian music

    # === Keyword V8.5.0 — Data Olahraga ===
    ATLET = auto()            # atlet — athletes
    MEDALI = auto()           # medali — Olympic medals

    # === Keyword V8.5.0 — Data Kuliner ===
    RESEP = auto()            # resep — recipes
    BUMBU = auto()            # bumbu — spices
    MINUMAN = auto()          # minuman — traditional drinks
    JAJANAN = auto()          # jajanan — street food

    # === Keyword V8.5.0 — Data Processing Lanjutan ===
    PIVOT_DATA = auto()       # pivot_data(data, key, value)
    AGGREGATE_DATA = auto()   # aggregate_data(data, key, func)
    UNIQUE_DATA = auto()      # unique_data(data, key)
    SAMPLE_DATA = auto()      # sample_data(data, n)
    HEAD_DATA = auto()        # head_data(data, n)
    TAIL_DATA = auto()        # tail_data(data, n)
    COUNT_DATA = auto()       # count_data(data, key)
    SUM_DATA = auto()         # sum_data(data, key)
    AVG_DATA = auto()         # avg_data(data, key)
    DISTINCT_DATA = auto()    # distinct_data(data, key)
    FLATTEN_DATA = auto()     # flatten_data(data)
    ZIP_DATA = auto()         # zip_data(d1, d2)
    ENUMERATE_DATA = auto()   # enumerate_data(data)
    CHUNK_DATA = auto()       # chunk_data(data, size)
    SEARCH_DATA = auto()      # search_data(data, query)

    # === Keyword V9.0.0 — Setara (Parity) ===
    GABUNG_SET = auto()       # gabung_set — set union
    IRIS_SET = auto()         # iris_set — set intersection
    SELISIH_SET = auto()      # selisih_set — set difference
    BUAT_SET = auto()         # buat_set — create set from list
    PILIH = auto()            # pilih — select/map from list
    KURANGI = auto()          # kurangi — reduce/fold
    ISI_ULANG = auto()        # isi_ulang — reset/clear
    SALIN = auto()            # salin — copy
    SIMPAN_KE = auto()        # simpan_ke — save to (improved)
    MUAT_ULANG = auto()       # muat_ulang — reload
    BERSIHKAN = auto()        # bersihkan — clean/clear
    TAMBAH_KE = auto()        # tambah_ke — append to
    HAPUS_DARI = auto()       # hapus_dari — remove from
    CARI_INDEKS = auto()      # cari_indeks — find index
    BALIKKAN = auto()         # balikkan — reverse (improved)
    GANDAKAN = auto()         # gandakan — duplicate
    ISI_DAERAH = auto()       # isi_daerah — fill range
    JUMLAH_KAN = auto()       # jumlah_kan — sum up
    RATA_KAN = auto()         # rata_kan — average
    MAKS_KAN = auto()         # maks_kan — max of
    MIN_KAN = auto()          # min_kan — min of
    ADA_SEMUA = auto()        # ada_semua — all true
    ADA_SALAH = auto()        # ada_salah — any true
    PETA_DARI = auto()        # peta_dari — dict from list
    KUNCIDARI = auto()        # kunci_dari — keys from dict
    NILAI_DARI = auto()       # nilai_dari — values from dict
    PASANGAN = auto()         # pasangan — zip/pair
    GABUNG_TEKS2 = auto()     # gabung_teks2 — join strings
    PISAH_TEKS2 = auto()      # pisah_teks2 — split string
    GANTI_TEKS = auto()       # ganti_teks — replace text
    POTONG_TEKS = auto()      # potong_teks — substring
    PANJANG_TEKS = auto()     # panjang_teks — string length
    HURUF_BESAR = auto()      # huruf_besar — uppercase
    HURUF_KECIL = auto()      # huruf_kecil — lowercase
    TRIM_TEKS = auto()        # trim_teks — strip whitespace
    MULAI_DENGAN2 = auto()    # mulai_dengan2 — starts with
    AKHIRI_DENGAN2 = auto()   # akhiri_dengan2 — ends with
    MENGANDUNG2 = auto()      # mengandung2 — contains

    # === Keyword V9.0.0 — Async/Await ===
    ASYNC = auto()            # async — async function
    TUNGGU_ASYNC = auto()     # tunggu_async — await

    # === Keyword V9.0.0 — Improved Error Handling ===
    TANGKAP_KETIKA = auto()  # tangkap_ketika — catch when
    TANGKAP_SEMUANYA = auto() # tangkap_semuanya — catch all

    # === Keyword V9.0.0 — Decorator Improvements ===
    DEKORATOR = auto()       # dekorator — define decorator
    SETELAH_DEKO = auto()    # setelah_deko — after decorator

    # === Keyword V9.0.0 — Yield From ===
    HASILKAN_DARI = auto()   # hasilkan_dari — yield from

    # === Keyword V9.0.0 — Comprehension Helpers ===
    UNTUK_SETIAP = auto()     # untuk_setiap — for each in comprehension
    SEBAGAI_KUNCI = auto()    # sebagai_kunci — as key (for sorting)
    SEBAGAI_NILAI = auto()    # sebagai_nilai — as value

    # === Keyword V9.0.0 — Improved Match/Case ===
    JIKA_POLA = auto()        # jika_pola — if pattern matches (guard)
    COCOK_DENGAN = auto()     # cocok_dengan — match with
    HAPUS_POLA = auto()       # hapus_pola — catch-all pattern

    # === Konversi Tipe ===
    KONVERT_ANGKA = auto()      # angka()
    KONVERT_TEKS = auto()       # teks()
    KONVERT_DESIMAL = auto()    # desimal()
    KONVERT_BENER_DARI = auto() # bener_dari()
    KONVERT_DAFTAR = auto()     # daftar()
    PANJANG = auto()            # len()
    SEKARANG = auto()           # now()
    FORMAT_RUPIAH = auto()      # format_rupiah()

    # === Operator Logika ===
    DAN = auto()            # AND
    ATAU = auto()           # OR
    BUKAN = auto()          # NOT

    # === Tipe Data ===
    INTEGER = auto()        # 42
    FLOAT = auto()          # 3.14
    STRING_DQ = auto()      # "hello" (double quote)
    STRING_SQ = auto()      # 'hello' (single quote)
    IDENTIFIER = auto()     # nama_variabel

    # === Operator Simbol ===
    PLUS = auto()           # +
    MINUS = auto()          # -
    STAR = auto()           # *
    SLASH = auto()          # /
    PERCENT = auto()        # %
    POWER = auto()          # **
    EQ = auto()             # ==
    NEQ = auto()            # !=
    GT = auto()             # >
    LT = auto()             # <
    GTE = auto()            # >=
    LTE = auto()            # <=
    PLUS_EQ = auto()        # +=
    MINUS_EQ = auto()       # -=
    STAR_EQ = auto()        # *=
    SLASH_EQ = auto()       # /=
    PERCENT_EQ = auto()     # %=
    POWER_EQ = auto()       # **=
    ASSIGN = auto()         # =

    # === Delimiter ===
    COLON = auto()          # :
    COMMA = auto()          # ,
    DOT = auto()            # .
    LPAREN = auto()         # (
    RPAREN = auto()         # )
    LBRACKET = auto()       # [
    RBRACKET = auto()       # ]
    LBRACE = auto()         # {
    RBRACE = auto()         # }
    ARROW = auto()          # ->
    QUESTION = auto()       # ? (ternary operator)
    COLON_EQ = auto()       # := (walrus operator)
    AT = auto()             # @ (decorator)
    OPTIONAL_CHAIN = auto() # ?. (optional chaining)
    NULL_COALESCE = auto()  # ?? (null coalescing)
    SPREAD = auto()         # ... (spread/unpack)
    ARROW_FUNC = auto()     # => (arrow function)

    # === Struktur ===
    NEWLINE = auto()        # \n
    INDENT = auto()         # indentation increase
    DEDENT = auto()         # indentation decrease

    # === EOF ===
    EOF = auto()


@dataclass(frozen=True)
class Token:
    """Representasi satu token dari source code NUSADATA."""

    type: TokenType
    value: str
    line: int
    column: int

    def __repr__(self) -> str:
        return f"Token({self.type.name}, {self.value!r}, L{self.line}:{self.column})"


# =============================================================================
# Keyword Mapping: string → TokenType (diurutkan dari yang terpanjang)
# =============================================================================

_KEYWORDS: dict[str, TokenType] = {
    # === Keyword Data Spesifik ===
    "masukin": TokenType.MASUKIN,
    "keluarin": TokenType.KELUARIN,
    "kelompokin": TokenType.KELOMPOKIN,
    "gambarrin": TokenType.GAMBARRIN,
    "gabungin": TokenType.GABUNGIN,
    "bersihin": TokenType.BERSIHIN,
    "analisisin": TokenType.ANALISISIN,
    "yang_duplikat": TokenType.YANG_DUPLIKAT,
    "yang_kosong": TokenType.YANG_KOSONG,
    "pakai": TokenType.PAKAI,
    "pake_python": TokenType.PAKE_PYTHON,
    "format_rupiah": TokenType.FORMAT_RUPIAH,
    "bener_dari": TokenType.KONVERT_BENER_DARI,
    # === Keyword Kondisi ===
    "atau_kalo": TokenType.ATAU_KALO,
    "kalo_gak": TokenType.KALO_GAK,
    # === Keyword ML & Cleaning ===
    "latihin": TokenType.LATIHIN,
    "tebakin": TokenType.TEBABAKIN,
    "pisahin": TokenType.PISAHIN,
    # === Keyword Database & I/O ===
    "sambung": TokenType.SAMBUNG,
    "akhirnya": TokenType.AKHIRNYA,
    "tangkap": TokenType.TANGKAP,
    "sekarang": TokenType.SEKARANG,
    "setiap": TokenType.SETIAP,
    "lempar": TokenType.LEMPAR,
    "rangkum": TokenType.RANGKUM,
    "urutin": TokenType.URUTIN,
    "saring": TokenType.SARING,
    "panjang": TokenType.PANJANG,
    "balikin": TokenType.BALIKIN,
    "tampilin": TokenType.TAMPILIN,
    "simpen": TokenType.SIMPEN,
    "tanya": TokenType.TANYA,
    # === Keyword Inti ===
    "konstanta": TokenType.KONSTANTA,
    "punya": TokenType.PUNYA,
    "bentuk": TokenType.BENTUK,
    "sampai": TokenType.SAMPAI,
    "ulang": TokenType.ULANG,
    "lanjut": TokenType.LANJUT,
    "bukan": TokenType.BUKAN,
    "salah": TokenType.SALAH,
    "bener": TokenType.BENER,
    "kosong": TokenType.KOSONG,
    "kirim": TokenType.KIRIM,
    "ambil": TokenType.AMBIL,
    "putar": TokenType.PUTAR,
    "leleh": TokenType.LELEH,
    "putus": TokenType.PUTUS,
    "buka": TokenType.BUKA,
    "pake": TokenType.PAKE,
    "dari": TokenType.DARI,
    "kalo": TokenType.KALO,
    "kalau": TokenType.KALO,
    "aksi": TokenType.AKSI,
    "teks": TokenType.KONVERT_TEKS,
    "angka": TokenType.KONVERT_ANGKA,
    "desimal": TokenType.KONVERT_DESIMAL,
    "daftar": TokenType.KONVERT_DAFTAR,
    "dan": TokenType.DAN,
    "atau": TokenType.ATAU,
    "step": TokenType.STEP,
    "dalam": TokenType.DALAM,
    "coba": TokenType.COBA,
    "stop": TokenType.STOP,
    "sebagai": TokenType.SEBAGAI,
    # === Keyword Upgrade v2 ===
    "untuk": TokenType.UNTUK,
    "pastikan": TokenType.PASTIKAN,
    "catat": TokenType.CATAT,
    "jenis": TokenType.JENIS,
    "secara": TokenType.SECARA,
    "cocokkan": TokenType.COCOKKAN,
    "hasilkan": TokenType.HASILKAN,
    "apa_aja": TokenType.APA_AJA,
    "berubah": TokenType.BERUBAH,
    "mati": TokenType.MATI,
    "hidup": TokenType.HIDUP,
    "semua": TokenType.SEMUA,
    "ada": TokenType.ADA,
    "apa": TokenType.APA,
    "pakai_ctx": TokenType.PAKAI_CTX,
    "sebagai_ctx": TokenType.SEBAGAI_CTX,
    "global": TokenType.GLOBAL,
    "nonlokal": TokenType.NONLOKAL,
    # === Keyword V4.0.0 — Sugar Syntax ===
    "tunggu": TokenType.TUNGGU,
    "keluar": TokenType.KELUAR,
    "tukar": TokenType.TUKAR,
    "kali": TokenType.KALI,
    "cetak": TokenType.CETAK,
    "hapus": TokenType.HAPUS,
    "simp": TokenType.SIMPAN,
    "cek": TokenType.CEK,
    # === Keyword V4.0.0 — Nusantara Builtins ===
    "terbilang": TokenType.TERBILANG,
    "rupiah": TokenType.RUPIAH_FMT,
    "tanggal_sekarang": TokenType.TANGGAL_SKR,
    "hari_ini": TokenType.HARI_INI,
    "bulan_ini": TokenType.BULAN_INI,
    "waktu_sekarang": TokenType.WAKTU_SKR,
    "sapaan": TokenType.SAPAAN,
    "acak": TokenType.ACAK,
    "provinsi": TokenType.PROVINSI,
    "gabung_teks": TokenType.GABUNG_TEKS,
    "pisah_teks": TokenType.PISAH_TEKS,
    # === Keyword V5.0.0 — Lebih Natural ===
    "jika": TokenType.JIKA,
    "maka": TokenType.MAKA,
    "selama": TokenType.SELAMA,
    "tidak": TokenType.TIDAK,
    "lebih_besar_dari": TokenType.LEBIH_BESAR,
    "lebih_kecil_dari": TokenType.LEBIH_KECIL,
    "sama_dengan": TokenType.SAMA_DENGAN,
    "berbeda_dengan": TokenType.BERBEDA,
    "ada_di": TokenType.ADA_DI,
    "tidak_ada_di": TokenType.TIDAK_ADA_DI,
    # === Keyword V5.0.0 — Lebih Nusantara ===
    "hari_libur": TokenType.HARI_LIBUR,
    "provinsi_detail": TokenType.PROVINSI_DETAIL,
    "format_indo": TokenType.FORMAT_INDO,
    "bulan_indo": TokenType.BULAN_INDO,
    "hari_indo": TokenType.HARI_INDO,
    "angka_romawi": TokenType.ANGKA_ROMAWI,
    "pencarian": TokenType.PENCARIAN,
    "hitung": TokenType.HITUNG,
    "gabung": TokenType.GABUNG,
    "balik": TokenType.BALIK,
    "potong": TokenType.POTONG,
    "ubah": TokenType.UBAH,
    "mengandung": TokenType.MENGANDUNG,
    "dimulai": TokenType.DIMULAI,
    "diakhiri": TokenType.DIAKHIRI,
    "kecilkan": TokenType.KECILKAN,
    "besarkan": TokenType.BESARKAN,
    # === Keyword V6.0.0 — Lebih Mudah ===
    "selesai": TokenType.SELESAI,
    "mulai": TokenType.MULAI,
    "berhenti": TokenType.BERHENTI,
    "ulangi": TokenType.ULANGI,
    "masukan": TokenType.MASUKAN,
    "tunggu_input": TokenType.TUNGGU_INPUT,
    # === Keyword V6.0.0 — Lebih Natural ===
    "jika_semua": TokenType.JIKA_SEMUA,
    "jika_ada": TokenType.JIKA_ADA,
    "apa_benar": TokenType.APA_BENAR,
    "pastikan_ada": TokenType.PASTIKAN_ADA,
    # === Keyword V6.0.0 — Lebih Nusantara ===
    "pulau": TokenType.PULAU,
    "suku": TokenType.SUKU,
    "bahasa_daerah": TokenType.BAHASA_DAERAH,
    "makanan_khas": TokenType.MAKANAN_KHAS,
    "senjata": TokenType.SENJATA,
    "tarian": TokenType.TARIAN,
    "budaya": TokenType.BUDAYA,
    "lagu_daerah": TokenType.LAGU_DAERAH,
    # === Keyword V6.0.0 — Math Operations ===
    "pangkat": TokenType.PANGKAT,
    "akar": TokenType.AKAR,
    "modulo": TokenType.MODULO_KW,
    "mutlak": TokenType.MUTLAK,
    "bulatkan": TokenType.BULATKAN,
    "maksimum": TokenType.MAKSIMUM,
    "minimum": TokenType.MINIMUM,
    # === Keyword V6.0.0 — List Operations ===
    "urutkan": TokenType.URUTKAN,
    "acak_acakan": TokenType.ACAK_ACAKAN,
    "hapus_duplikat": TokenType.HAPUS_DUPLIKAT,
    "gabungkan": TokenType.GABUNGKAN,
    "sisipkan": TokenType.SISIPKAN,
    "hitung_elemen": TokenType.HITUNG_ELEMEN,
    # === Keyword V6.0.0 — String Operations ===
    "potongan": TokenType.POTONGAN,
    "ganti_semua": TokenType.GANTI_SEMUA,
    "mulai_dengan": TokenType.MULAI_DENGAN,
    "akhiri_dengan": TokenType.AKHIRI_DENGAN,
    # === Keyword V7.0.0 — Ekspresif ===
    "lainnya": TokenType.LAINNYA,
    # === Keyword V7.0.0 — Lebih Nusantara ===
    "mata_uang": TokenType.MATA_UANG,
    "pahlawan": TokenType.PAHLAWAN,
    "tokoh_bangsa": TokenType.TOKOH_BANGSA,
    "bahasa_pemrograman": TokenType.BAHASA_PEMROGRAMAN,
    "pulau_nusantara": TokenType.PULAU_NUSANTARA,
    "provinsi_lengkap": TokenType.PROVINSI_LENGKAP,
    "suku_bangsa": TokenType.SUKU_BANGSA,
    "tarian_tradisional": TokenType.TARIAN_TRADISIONAL,
    "makanan_nusantara": TokenType.MAKANAN_NUSANTARA,
    # === Keyword V7.0.0 — Math Lanjutan ===
    "logaritma": TokenType.LOGARITMA,
    "sin": TokenType.SIN,
    "cos": TokenType.COS,
    "tak_hingga": TokenType.TAKHINGGA,
    # === Keyword V7.0.0 — File I/O ===
    "baca_file": TokenType.BACA_FILE,
    "tulis_file": TokenType.TULIS_FILE,
    # === Keyword V7.0.0 — Regex ===
    "cocok_reguler": TokenType.COCOK_REGULER,
    "cari_reguler": TokenType.CARI_REGULER,
    # === Keyword V8.0.0 — Data Geografi ===
    "gunung": TokenType.GUNUNG,
    "sungai": TokenType.SUNGAI,
    "danau": TokenType.DANAU,
    "pantai": TokenType.PANTAI,
    "taman_nasional": TokenType.TAMAN_NASIONAL,
    # === Keyword V8.0.0 — Data Sejarah ===
    "kerajaan": TokenType.KERAJAAN,
    "penemuan": TokenType.PENEMUAN,
    # === Keyword V8.0.0 — Data Ekonomi ===
    "universitas": TokenType.UNIVERSITAS,
    "liga": TokenType.LIGA,
    "maskapai": TokenType.MASKAPAI,
    "ekspor": TokenType.EKSPOR,
    # === Keyword V8.0.0 — Data Alam ===
    "flora": TokenType.FLORA,
    "fauna": TokenType.FAUNA,
    # === Keyword V8.0.0 — Data Processing ===
    "filter_data": TokenType.FILTER_DATA,
    "sort_data": TokenType.SORT_DATA,
    "group_data": TokenType.GROUP_DATA,
    "statistik": TokenType.STATISTIK,
    "format_tabel": TokenType.FORMAT_TABEL,
    "cari_data": TokenType.CARI_DATA,
    "gabung_data": TokenType.GABUNG_DATA,
    # === Keyword V8.5.0 — Data Tambahan ===
    "kota_besar": TokenType.KOTA_BESAR,
    "alat_musik": TokenType.ALAT_MUSIK,
    "kain_tradisional": TokenType.KAIN_TRADISIONAL,
    "upacara_adat": TokenType.UPACARA_ADAT,
    "tokoh_pewayangan": TokenType.TOKOH_PEWAYANGAN,
    "candi": TokenType.CANDI,
    "arsitektur": TokenType.ARSITEKTUR,
    "tumbuhan_obat": TokenType.TUMBUHAN_OBAT,
    "bunga": TokenType.BUNGA,
    "buah": TokenType.BUAH,
    "sayur": TokenType.SAYUR,
    "ikan": TokenType.IKAN,
    "burung": TokenType.BURUNG,
    "reptil": TokenType.REPTIL,
    "serangga": TokenType.SERANGGA,
    "startup": TokenType.STARTUP,
    "bumn": TokenType.BUMN,
    "merek": TokenType.MEREK,
    "film": TokenType.FILM,
    "lagu_nasional": TokenType.LAGU_NASIONAL,
    "puisi": TokenType.PUISI,
    "sastra": TokenType.SASTRA,
    "seni_rupa": TokenType.SENI_RUPA,
    "musik_indo": TokenType.MUSIK_INDO,
    "atlet": TokenType.ATLET,
    "medali": TokenType.MEDALI,
    "resep": TokenType.RESEP,
    "bumbu": TokenType.BUMBU,
    "minuman": TokenType.MINUMAN,
    "jajanan": TokenType.JAJANAN,
    "pivot_data": TokenType.PIVOT_DATA,
    "aggregate_data": TokenType.AGGREGATE_DATA,
    "unique_data": TokenType.UNIQUE_DATA,
    "sample_data": TokenType.SAMPLE_DATA,
    "head_data": TokenType.HEAD_DATA,
    "tail_data": TokenType.TAIL_DATA,
    "count_data": TokenType.COUNT_DATA,
    "sum_data": TokenType.SUM_DATA,
    "avg_data": TokenType.AVG_DATA,
    "distinct_data": TokenType.DISTINCT_DATA,
    "flatten_data": TokenType.FLATTEN_DATA,
    "zip_data": TokenType.ZIP_DATA,
    "enumerate_data": TokenType.ENUMERATE_DATA,
    "chunk_data": TokenType.CHUNK_DATA,
    "search_data": TokenType.SEARCH_DATA,
    # === Keyword V9.0.0 — Setara (Parity) ===
    "gabung_set": TokenType.GABUNG_SET,
    "iris_set": TokenType.IRIS_SET,
    "selisih_set": TokenType.SELISIH_SET,
    "buat_set": TokenType.BUAT_SET,
    "pilih": TokenType.PILIH,
    "kurangi": TokenType.KURANGI,
    "isi_ulang": TokenType.ISI_ULANG,
    "salin": TokenType.SALIN,
    "muat_ulang": TokenType.MUAT_ULANG,
    "bersihkan": TokenType.BERSIHKAN,
    "tambah_ke": TokenType.TAMBAH_KE,
    "hapus_dari": TokenType.HAPUS_DARI,
    "cari_indeks": TokenType.CARI_INDEKS,
    "balikkan": TokenType.BALIKKAN,
    "gandakan": TokenType.GANDAKAN,
    "isi_daerah": TokenType.ISI_DAERAH,
    "jumlah_kan": TokenType.JUMLAH_KAN,
    "rata_kan": TokenType.RATA_KAN,
    "maks_kan": TokenType.MAKS_KAN,
    "min_kan": TokenType.MIN_KAN,
    "ada_semua": TokenType.ADA_SEMUA,
    "ada_salah": TokenType.ADA_SALAH,
    "peta_dari": TokenType.PETA_DARI,
    "kunci_dari": TokenType.KUNCIDARI,
    "nilai_dari": TokenType.NILAI_DARI,
    "pasangan": TokenType.PASANGAN,
    "ganti_teks": TokenType.GANTI_TEKS,
    "potong_teks": TokenType.POTONG_TEKS,
    "panjang_teks": TokenType.PANJANG_TEKS,
    "huruf_besar": TokenType.HURUF_BESAR,
    "huruf_kecil": TokenType.HURUF_KECIL,
    "trim_teks": TokenType.TRIM_TEKS,
    "mulai_dengan2": TokenType.MULAI_DENGAN2,
    "akhiri_dengan2": TokenType.AKHIRI_DENGAN2,
    "mengandung2": TokenType.MENGANDUNG2,
    "async": TokenType.ASYNC,
    "tunggu_async": TokenType.TUNGGU_ASYNC,
    "untuk_setiap": TokenType.UNTUK_SETIAP,
    "tangkap_ketika": TokenType.TANGKAP_KETIKA,
    "tangkap_semua": TokenType.TANGKAP_SEMUANYA,
    "dekorator": TokenType.DEKORATOR,
    "setelah_deko": TokenType.SETELAH_DEKO,
    "hasilkan_dari": TokenType.HASILKAN_DARI,
    "sebagai_kunci": TokenType.SEBAGAI_KUNCI,
    "sebagai_nilai": TokenType.SEBAGAI_NILAI,
    "jika_pola": TokenType.JIKA_POLA,
    "cocok_dengan": TokenType.COCOK_DENGAN,
    "hapus_pola": TokenType.HAPUS_POLA,
}


# =============================================================================
# Tokenizer
# =============================================================================

class LexerError(Exception):
    """Error yang terjadi saat proses tokenisasi."""

    def __init__(self, message: str, line: int, column: int, filename: str = "<stdin>") -> None:
        self.line = line
        self.column = column
        self.filename = filename
        super().__init__(message)

    def friendly_message(self) -> str:
        """Generate error message ramah pengguna ala NUSADATA."""
        return (
            f"┌─────────────────────────────────────────────────────┐\n"
            f"│  ❌  Lexer Error di {self.filename}:{self.line}:{self.column}\n"
            f"│                                                     │\n"
            f"│  {self.args[0]}\n"
            f"│                                                     │\n"
            f"│  💡 Cek ejaan kode kamu ya! 😊                      │\n"
            f"└─────────────────────────────────────────────────────┘"
        )


class NusaLexer:
    """
    Tokenizer untuk bahasa NUSADATA.

    Mengubah source code NUSADATA menjadi aliran token
    yang dapat diproses oleh parser.

    Fitur:
    - Mengenali semua keyword NUSADATA (60+)
    - Handle indentasi Python-style (INDENT/DEDENT)
    - Komentar satu baris (//) dan multi baris (/* */)
    - String dengan escape sequences
    - Operator aritmatika, perbandingan, assignment
    - Error handling ramah pengguna

    Contoh penggunaan:
        lexer = NusaLexer()
        tokens = lexer.tokenize('tampilin "Halo, Dunia!"')
    """

    def tokenize(self, source: str, filename: str = "<stdin>") -> list[Token]:
        """
        Tokenize source code NUSADATA menjadi list token.

        Args:
            source: Source code NUSADATA
            filename: Nama file (untuk error messages)

        Returns:
            List Token yang sudah ter-tokenize

        Raises:
            LexerError: Jika ada karakter atau syntax yang tidak dikenali
        """
        tokens: list[Token] = []
        lines = source.split("\n")

        # Pre-process: remove multi-line comments first
        cleaned = []
        in_ml_comment = False
        for line in lines:
            if in_ml_comment:
                end = line.find("*/")
                if end >= 0:
                    line = line[end + 2:]
                    in_ml_comment = False
                else:
                    cleaned.append("")
                    continue
            # Remove multi-line comment blocks
            while "/*" in line:
                start = line.find("/*")
                end = line.find("*/", start + 2)
                if end >= 0:
                    line = line[:start] + line[end + 2:]
                else:
                    line = line[:start]
                    in_ml_comment = True
                    break
            cleaned.append(line)
        lines = cleaned

        # Pre-process: handle line continuations and strip inline comments
        processed_lines: list[str] = []
        for line in lines:
            # Remove single-line comments (//)
            in_string = False
            string_char = ""
            comment_pos = -1
            i = 0
            while i < len(line):
                ch = line[i]
                if in_string:
                    if ch == "\\":
                        i += 2
                        continue
                    if ch == string_char:
                        in_string = False
                else:
                    if ch in ('"', "'"):
                        in_string = True
                        string_char = ch
                    elif ch == "/" and i + 1 < len(line) and line[i + 1] == "/":
                        comment_pos = i
                        break
                i += 1
            if comment_pos >= 0:
                line = line[:comment_pos]
            processed_lines.append(line)

        # Tokenize each line
        line_num = 0
        indent_stack: list[int] = [0]
        pending_newline = False

        for line_idx, line in enumerate(processed_lines):
            line_num = line_idx + 1

            # Calculate indentation
            stripped = line.lstrip(" \t")
            if stripped == "":
                # Empty line - skip but track for potential dedent
                continue

            indent = len(line) - len(stripped)
            col = 1

            # Handle indentation changes
            if indent > indent_stack[-1]:
                indent_stack.append(indent)
                tokens.append(Token(TokenType.INDENT, "INDENT", line_num, col))
            elif indent < indent_stack[-1]:
                while indent_stack[-1] > indent:
                    indent_stack.pop()
                    tokens.append(Token(TokenType.DEDENT, "DEDENT", line_num, col))
                if indent_stack[-1] != indent:
                    raise LexerError(
                        f"Indentasi tidak konsisten di baris {line_num}",
                        line_num, col, filename,
                    )

            # Tokenize the line content
            col = 1
            pos = 0
            content = stripped

            while pos < len(content):
                ch = content[pos]

                # Skip spaces (not tabs at start - those are indentation)
                if ch == " ":
                    pos += 1
                    col += 1
                    continue

                # Tab (should only be at start for indentation)
                if ch == "\t":
                    pos += 1
                    col += 1
                    continue

                # Number
                if ch.isdigit() or (ch == "." and pos + 1 < len(content) and content[pos + 1].isdigit()):
                    token, consumed = self._read_number(content, pos, line_num, col)
                    tokens.append(token)
                    pos += consumed
                    col += consumed
                    continue

                # String (double quote)
                if ch == '"':
                    token, consumed = self._read_string(content, pos, line_num, col, '"', filename)
                    tokens.append(token)
                    pos += consumed
                    col += consumed
                    continue

                # String (single quote)
                if ch == "'":
                    token, consumed = self._read_string(content, pos, line_num, col, "'", filename)
                    tokens.append(token)
                    pos += consumed
                    col += consumed
                    continue

                # Multi-line comment: /*
                if ch == "/" and pos + 1 < len(content) and content[pos + 1] == "*":
                    # Find closing */
                    end = content.find("*/", pos + 2)
                    if end == -1:
                        raise LexerError(
                            "Komentar multi baris tidak ditutup (butuh '*/')",
                            line_num, col, filename,
                        )
                    consumed = end + 2 - pos
                    pos += consumed
                    col += consumed
                    continue

                # Single-line comment: //
                if ch == "/" and pos + 1 < len(content) and content[pos + 1] == "/":
                    break  # Rest of line is comment

                # Identifier or keyword
                if ch.isalpha() or ch == "_":
                    token, consumed = self._read_identifier_or_keyword(content, pos, line_num, col)
                    tokens.append(token)
                    pos += consumed
                    col += consumed
                    continue

                # Operators and delimiters
                token, consumed = self._read_operator_or_delimiter(content, pos, line_num, col, filename)
                tokens.append(token)
                pos += consumed
                col += consumed

            # Add newline at end of each line
            tokens.append(Token(TokenType.NEWLINE, "\\n", line_num, col))

        # Close any remaining indents
        while len(indent_stack) > 1:
            indent_stack.pop()
            tokens.append(Token(TokenType.DEDENT, "DEDENT", line_num, 1))

        # Add EOF
        tokens.append(Token(TokenType.EOF, "", line_num + 1, 1))

        return tokens

    def tokenize_file(self, filepath: str | Path) -> list[Token]:
        """
        Tokenize file NUSADATA.

        Args:
            filepath: Path ke file .nds

        Returns:
            List Token

        Raises:
            FileNotFoundError: Jika file tidak ditemukan
            LexerError: Jika ada error saat tokenisasi
        """
        path = Path(filepath)
        if not path.exists():
            raise FileNotFoundError(f"File tidak ditemukan: {path}")

        if path.suffix != ".nds":
            raise ValueError(f"Ekstensi file harus .nds, dapat: {path.suffix}")

        source = path.read_text(encoding="utf-8")
        return self.tokenize(source, filename=str(path))

    # =========================================================================
    # Internal helpers
    # =========================================================================

    def _read_number(self, content: str, start: int, line: int, col: int) -> tuple[Token, int]:
        """Read integer or float literal."""
        pos = start
        has_dot = False

        while pos < len(content) and (content[pos].isdigit() or content[pos] == "."):
            if content[pos] == ".":
                if has_dot:
                    break
                has_dot = True
            pos += 1

        value = content[start:pos]
        token_type = TokenType.FLOAT if has_dot else TokenType.INTEGER
        return Token(token_type, value, line, col), pos - start

    def _read_string(
        self, content: str, start: int, line: int, col: int,
        quote: str, filename: str,
    ) -> tuple[Token, int]:
        """Read string literal with escape sequences."""
        pos = start + 1  # skip opening quote
        chars: list[str] = []

        has_interpolation = False
        while pos < len(content):
            ch = content[pos]
            if ch == "\\" and pos + 1 < len(content):
                next_ch = content[pos + 1]
                escape_map = {"n": "\n", "t": "\t", "\\": "\\", '"': '"', "'": "'"}
                chars.append(escape_map.get(next_ch, next_ch))
                pos += 2
                continue
            # String interpolation: ${...}
            if ch == "$" and pos + 1 < len(content) and content[pos + 1] == "{":
                has_interpolation = True
                chars.append("$")
                chars.append("{")
                pos += 2
                depth = 1
                while pos < len(content) and depth > 0:
                    ic = content[pos]
                    if ic == "{":
                        depth += 1
                    elif ic == "}":
                        depth -= 1
                    chars.append(ic)
                    pos += 1
                continue
            if ch == quote:
                pos += 1  # skip closing quote
                value = "".join(chars)
                token_type = TokenType.STRING_DQ if quote == '"' else TokenType.STRING_SQ
                return Token(token_type, value, line, col), pos - start
            chars.append(ch)
            pos += 1

        raise LexerError(
            f"String tidak ditutup (butuh '{quote}' pendamping)",
            line, col, filename,
        )

    def _read_identifier_or_keyword(
        self, content: str, start: int, line: int, col: int,
    ) -> tuple[Token, int]:
        """Read identifier and check if it's a keyword."""
        pos = start
        while pos < len(content) and (content[pos].isalnum() or content[pos] == "_"):
            pos += 1

        word = content[start:pos]

        # Check keyword map
        if word in _KEYWORDS:
            return Token(_KEYWORDS[word], word, line, col), pos - start

        return Token(TokenType.IDENTIFIER, word, line, col), pos - start

    def _read_operator_or_delimiter(
        self, content: str, start: int, line: int, col: int, filename: str,
    ) -> tuple[Token, int]:
        """Read operator or delimiter token."""
        ch = content[start]
        remaining = content[start:]        # Three-character operators first
        three_char = remaining[:3] if len(remaining) >= 3 else ""
        three_char_map: dict[str, TokenType] = {
            "...": TokenType.SPREAD,
            "**=": TokenType.POWER_EQ,
        }
        if three_char in three_char_map:
            return Token(three_char_map[three_char], three_char, line, col), 3

        # Two-character operators
        two_char = remaining[:2] if len(remaining) >= 2 else ""

        op_map: dict[str, TokenType] = {
            "**": TokenType.POWER,
            "+=": TokenType.PLUS_EQ,
            "-=": TokenType.MINUS_EQ,
            "*=": TokenType.STAR_EQ,
            "/=": TokenType.SLASH_EQ,
            "%=": TokenType.PERCENT_EQ,
            "==": TokenType.EQ,
            "!=": TokenType.NEQ,
            ">=": TokenType.GTE,
            "<=": TokenType.LTE,
            "->": TokenType.ARROW,
            ":=": TokenType.COLON_EQ,
            "|>": TokenType.PIPE,
            "?.": TokenType.OPTIONAL_CHAIN,
            "??": TokenType.NULL_COALESCE,
            "=>": TokenType.ARROW_FUNC,
        }

        if two_char in op_map:
            return Token(op_map[two_char], two_char, line, col), 2

        # Single-character operators
        single_map: dict[str, TokenType] = {
            "+": TokenType.PLUS,
            "-": TokenType.MINUS,
            "*": TokenType.STAR,
            "/": TokenType.SLASH,
            "%": TokenType.PERCENT,
            ">": TokenType.GT,
            "<": TokenType.LT,
            "=": TokenType.ASSIGN,
            ":": TokenType.COLON,
            ",": TokenType.COMMA,
            ".": TokenType.DOT,
            "(": TokenType.LPAREN,
            ")": TokenType.RPAREN,
            "[": TokenType.LBRACKET,
            "]": TokenType.RBRACKET,
            "{": TokenType.LBRACE,
            "}": TokenType.RBRACE,
            "?": TokenType.QUESTION,
            "@": TokenType.AT,
        }




        if ch in single_map:
            return Token(single_map[ch], ch, line, col), 1

        raise LexerError(
            f"Karakter tidak dikenali: '{ch}' (Unicode: U+{ord(ch):04X})",
            line, col, filename,
        )


# =============================================================================
# Convenience function
# =============================================================================

def tokenize(source: str, filename: str = "<stdin>") -> list[Token]:
    """Tokenize source code NUSADATA (convenience function)."""
    return NusaLexer().tokenize(source, filename)


def tokenize_file(filepath: str | Path) -> list[Token]:
    """Tokenize file NUSADATA (convenience function)."""
    return NusaLexer().tokenize_file(filepath)

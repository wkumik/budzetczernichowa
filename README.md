# Budżet Czernichowa

Nieoficjalna strona, która pokazuje budżet gminy Czernichów (powiat krakowski) po ludzku: https://budzetczernichowa.vercel.app

- `dane.py`: kwoty przepisane z projektu uchwały budżetowej na 2027 r. (druk nr 9) i WPF (druk nr 10)
- `sprawdz.py`: porównuje wszystkie sumy z dokumentem, co do grosza
- `szablon.html` + `build.py`: tworzą `public/index.html` i `public/budzet-2027.csv`

Zmiana danych: popraw `dane.py`, uruchom `python build.py`. Strona się nie zbuduje, jeśli sumy się nie zgadzają.
Po uchwaleniu budżetu trzeba porównać kwoty z ostateczną uchwałą i zmienić informację „To projekt budżetu” w `szablon.html`.

Font: Atkinson Hyperlegible Next (OFL, `public/fonts/OFL.txt`).

# Budżet Czernichowa

Nieoficjalna strona, która pokazuje budżet gminy Czernichów (powiat krakowski) po ludzku: https://budzetczernichowa.vercel.app

- `dane.py`: kwoty przepisane z uchwały budżetowej na 2027 r. (nr XXXIII.473.2026) i WPF (nr XXXIII.474.2026)
- `dane2026.py`: budżet na 2026 r. z dnia uchwalenia (nr XXI.285.2025), do porównania
- `historia.py`: plany i wykonanie z lat 2021–2025, dług od 2020 r., wydatki na oświatę i ludność od 2015 r., stan na 30.09.2026
- `sprawdz.py`: porównuje wszystkie sumy z dokumentem, co do grosza
- `szablon.html` + `build.py`: tworzą `public/index.html` i `public/budzet-2027.csv`

Zmiana danych: popraw `dane.py`, uruchom `python build.py`. Strona się nie zbuduje, jeśli sumy się nie zgadzają.
Dane pokazują budżet w dniu uchwalenia, 18 grudnia 2026. Późniejsze zmiany budżetu nie są uwzględnione. Kilka kwot w opisach w `dane.py` i `szablon.html` jest wpisanych ręcznie.

Font: Atkinson Hyperlegible Next (OFL, `public/fonts/OFL.txt`).

# Hlášení rozhlasu Těškovice pro TV

Každou hodinu se stáhne nejnovější hlášení z
https://www.teskovice.cz/aktuality/hlaseni-rozhlasu/ a zobrazí se jako stránka
s velkým písmem na pevné adresě – tu stačí nastavit v televizi.

## Zprovoznění (jednou)

1. Na GitHubu vytvořte **nový veřejný repozitář** (např. `teskovice-hlaseni`).
2. Nahrajte do něj obsah této složky (**Add file → Upload files**, včetně složky `.github`).
   Pozn.: složky začínající tečkou se při přetažení někdy vynechají – pak workflow
   vytvořte ručně: **Add file → Create new file**, název `.github/workflows/update.yml`
   a vložte obsah souboru.
3. **Settings → Actions → General → Workflow permissions** → *Read and write permissions* → Save.
4. **Actions → Aktualizace hlášení → Run workflow** (první ruční spuštění).
   Zkontrolujte v logu řádek `OK: 12 hlášení` (počet podle aktuálního týdne).
5. **Settings → Pages** → Source: *Deploy from a branch*, Branch: `main`, složka `/docs` → Save.
6. Za minutu je stránka na `https://<vaše-jméno>.github.io/teskovice-hlaseni/`.

Tuhle adresu nastavte v TV jako domovskou stránku prohlížeče.

## Poznámky

- Commit vzniká jen při novém hlášení (zhruba jednou týdně), takže repozitář je
  „aktivní“ a GitHub naplánované spouštění nevypne.
- Když se stažení nepovede, stránka se nepřepíše – zůstane poslední platné hlášení.
- Pokud web obce změní vzhled, upravte funkci `extract_items` v `hlaseni_tv.py`.

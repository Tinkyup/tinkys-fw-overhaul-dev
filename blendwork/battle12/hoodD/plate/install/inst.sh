# Installs the staged Credna back plate and skirt panel fix. Refuses while the game is open. The launcher may stay open (no IPS change, no Set up).
cd /home/claude; N=deliver195/native12; K=$N/credna-plate; ST=credna-plate-y756qw4p; export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=2
T=$(/mnt/c/Windows/System32/tasklist.exe /FO CSV /NH) && [ -n "$T" ] || { echo "cannot list processes, not installing"; exit 1; }
R=$(echo "$T" | grep -vi '^"ObeliskChamber-launcher.exe"' | grep -iE 'obelisk|fortune|ryujinx|yuzu|eden|citron|suyu|sudachi|torzu') && { echo "NOT INSTALLED, still open:"; echo "$R"; exit 2; }
[ "$(cat $N/latest.txt)" = $ST ] || { echo "latest.txt is not $ST"; exit 1; }
[ "$(sha256sum < $N/manifest.csv | cut -c1-8)" = aa2cec96 ] || { echo "manifest changed"; exit 1; }
python3 -B native12/update.py $N/$ST/before-manifest.csv --install > $K/install.log 2>&1; e=$?; tail -3 $K/install.log; echo install exit $e; [ $e = 0 ] || exit 1
(python3 -B native12/audit_live.py > $K/live.log 2>&1; echo live exit $?; tail -3 $K/live.log | cut -c1-300) & a=$!
(python3 -B native12/check_recruits.py > $K/rec.log 2>&1; echo recruits exit $?; tail -2 $K/rec.log | cut -c1-300) & b=$!
(cp "$N/$ST/Tinkys FW Overhaul 1.2 WIP.zip" deliver195/ && sha256sum "deliver195/Tinkys FW Overhaul 1.2 WIP.zip") & c=$!
wait $a $b $c
O="/mnt/c/Switch/Fire Emblem Fortune's Weave/ObeliskChamber-0.2.0/mods"
sha256sum "$O/Mods/romfs/Character/CD/x06/CD_x06.bfres.zst" $N/$ST/Mods/romfs/Character/CD/x06/CD_x06.bfres.zst
python3 -B - <<'P'
import csv,hashlib
O="/mnt/c/Switch/Fire Emblem Fortune's Weave/ObeliskChamber-0.2.0/mods/"
rows=list(csv.DictReader(open('/home/claude/deliver195/native12/manifest.csv',encoding='utf-8-sig')))
bad=[r['File'] for r in rows if hashlib.sha256(open(O+r['File'],'rb').read()).hexdigest()!=r['SHA256']]
print(len(rows),'live files checked against the manifest; mismatches',bad)
P

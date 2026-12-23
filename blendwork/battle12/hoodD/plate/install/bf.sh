set -e
cd /home/claude/deliver195/native12/credna-plate; mkdir -p before-body
[ -f before-body/Credna.blend ] || cp -p /home/claude/blendwork/battle12/Credna.blend before-body/
cp -p before-body/Credna.blend /tmp/cb_try.blend; export SRC='Credna • Original • CD_006_Dress' R=${R:-0.03}
taskset -c 2,3 blender -b --factory-startup --disable-autoexec /tmp/cb_try.blend --python bodyfix2.py 2>&1 | grep -E "BODY|Error"
taskset -c 2,3 blender -b --factory-startup --disable-autoexec /tmp/cb_try.blend --python dump.py -- try.npz 2>&1 | grep DUMP
sed -e "s#credna-plate/final.npz#credna-plate/try.npz#" -e "s#credna-snug/p22.blend#credna-snug/p23.blend#" mk22.py > mk23.py
sed -i "s/for dst,src in (('Credna • Hood revised','Credna • Original • CD_006_Dress'),('Credna • CD_414a_Dress','Credna • CD_414a_Dress')):/for dst,src in (('Credna • Hood revised','Credna • Original • CD_006_Dress'),('Credna • CD_414a_Dress','Credna • CD_414a_Dress'),('Credna • CD_414a_Body','Credna • CD_414a_Body')):/" mk23.py
taskset -c 2,3 blender -b --factory-startup --disable-autoexec ../credna-snug/p21.blend --python mk23.py 2>&1 | grep -E "MK22|Error"
cd ../credna-snug; B=p23 bash ps.sh; python3 pssum.py ps_p23.log | head -2; B=p23 bash bs.sh; python3 bssum.py bs_p23.log

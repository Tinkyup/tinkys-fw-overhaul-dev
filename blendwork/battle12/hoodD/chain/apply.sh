set -eu
cd /home/claude
cmp blendwork/battle12/Credna.blend deliver195/native12/credna-chain/before/Credna.blend
blender -b --factory-startup --disable-autoexec --python-exit-code 1 blendwork/battle12/Credna.blend --python blendwork/battle12/hoodD/chain/apply_chain.py 2>&1 | grep -E "CHAIN|Error|Trace|Assert"
blender -b --factory-startup --disable-autoexec --python-exit-code 1 blendwork/battle12/Credna.blend --python blendwork/battle12/hoodD/chain/apply_chain.py 2>&1 | grep -E "CHAIN|Error|Trace|Assert"

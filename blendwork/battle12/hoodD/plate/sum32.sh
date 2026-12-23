cd /home/claude/deliver195/native12/credna-snug
for b in p16j p22 p32; do python3 pssum.py ps_$b.log | sed -n 2,3p; done
python3 pssum.py psw_p16j.log | sed -n 2p
for b in p22 p32; do python3 vsdiff.py vs_p16j.log vs_$b.log; done
python3 vsdiff.py vs_p22.log vs_p32.log

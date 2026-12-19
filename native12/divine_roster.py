"""Battle variants in the native wardrobe only. Keep the old package unchanged."""
from outfit_alt_data import PIDS as stock,P3_PIDS
# model, donor, person, signature weapon, second attachment
looks=[
    ('x04','420a','マーズ','W1_020','Jnt_R_ClothCD1__Mr_12'),
    ('x07','419a','カーラ','W4_017_Bw','Jnt_R_ClothCD1__Sr_11'),
    ('x06','414a','クレール','W3_020','Jnt_R_ClothCD1__Cr_02')]
PIDS=stock+['PID_'+pid for _,_,pid,_,_ in looks]
assert len(set(PIDS))==len(PIDS)

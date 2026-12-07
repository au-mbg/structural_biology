# Omicron Spike-ACE2 analysis
# by Ebbe Sloth Andersen 6/12-2021

reinit
bg_color white

fetch 7vxf, async=0
set_view (\
    -0.642304122,   -0.111512370,   -0.758292854,\
    -0.766280591,    0.114031054,    0.632303357,\
     0.015959071,    0.987198472,   -0.158692852,\
     0.001302164,   -0.000279963, -746.199401855,\
   191.311950684,  189.144256592,  207.814636230,\
   588.309265137,  904.089416504,  -20.000000000 )
hide everything, resn NAG
hide everything
set ribbon_width, 10
show ribbon, 7vxf
hide everything, chain C
color cyan, chain A
color grey, chain B
color grey, chain D

# Omicron
hide everything
show ribbon, 7vxf
color red, resi 67+69+70+95+142+143+144+145+211+339+371+373+375+417+440+446+477+478+484+493+496+498+501+505+547+614+655+679+681+764+796+856+954+969+981
color yellow, resi 69+70+142+143+144+211
show spheres, name CA and resi 67+69+70+95+142+143+144+145+211+339+371+373+375+417+440+446+477+478+484+493+496+498+501+505+547+614+655+679+681+764+796+856+954+969+981
hide everything, chain B+C+D
scene F1, store, Spike protein with Omicron mutations shown.

# ACE2 interaktion
show ribbon, chain C
color green, chain C
scene F2, store, ACE2 receptor binding

# Antibody interaktion
fetch 7l2d, async=0
align 7l2d, 7vxf
hide everything, 7vxf
hide everything, 7l2d
show ribbon, chain A and 7l2d
color red, 7l2d and resi 67+69+70+95+142+143+144+145+211+339+371+373+375+417+440+446+477+478+484+493+496+498+501+505+547+614+655+679+681+764+796+856+954+969+981
color yellow, 7l2d and resi 69+70+142+143+144+211
show spheres, 7l2d and name CA and chain A and resi 67+69+70+95+142+143+144+145+211+339+371+373+375+417+440+446+477+478+484+493+496+498+501+505+547+614+655+679+681+764+796+856+954+969+981
set sphere_scale, 2, (all)
set_view (\
    -0.642304122,   -0.111512370,   -0.758292854,\
    -0.766280591,    0.114031054,    0.632303357,\
     0.015959071,    0.987198472,   -0.158692852,\
     0.001302164,   -0.000279963, -746.199401855,\
   191.311950684,  189.144256592,  207.814636230,\
   588.309265137,  904.089416504,  -20.000000000 )
show ribbon, chain L+H
color red, chain L+H
scene F3, store, Antibody binding

scene F1


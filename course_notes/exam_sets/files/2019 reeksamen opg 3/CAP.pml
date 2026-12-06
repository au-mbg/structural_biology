# Get DNA
reinit
fetch 2CGP, type=pdb1, async=0, name=DNA
remove solvent
split_states DNA
remove chain A
delete DNA

# Get CAP-cAMP
fetch 2CGP, type=pdb1, async=0, name=CAP
remove solvent
split_states CAP
remove ( CAP_0001 & chain B )
remove ( CAP_0001 & chain C )
remove ( CAP_0002 & chain B )
remove ( CAP_0002 & chain C )
alter CAP_0002, chain='B'
delete CAP
create CAP, (CAP_0001 or CAP_0002)
delete CAP_*

# Get apo-CAP
fetch 2WC2, name=APO

# Align apo-CAP to CAP-cAMP
align APO, CAP

# Set view perpendicular to symmetry axis
set_view (\
     0.180292696,   -0.510658026,    0.840667665,\
     0.088168859,    0.859622538,    0.503263414,\
    -0.979653537,   -0.016613970,    0.200008124,\
     0.000000000,    0.000000000, -256.178466797,\
   -22.536174774,   39.045471191,   23.400175095,\
   201.973052979,  310.383880615,   20.000000000 )

# Color 
util.cbaw DNA*
color white, CAP
color white, APO
sele resi 180-192
color red, sele
deselect
sele ////CMP`621 or ////CMP`622
show spheres, sele
util.cbay sele
deselect

# Store scenes
disable CAP
disable DNA*
scene F1, store, CAP without ligand.
disable APO
enable CAP
scene F2, store, CAP bound to cAMP.
enable DNA*
scene F3, store, CAP bound to cAMP and DNA.

# Show DNA helix as sticks and show only recognition helix
hide everything, CAP
sele resi 180-192 & CAP
show cartoon, sele
util.cbak sele
hide cartoon, DNA*
show sticks, DNA*
util.cbaw DNA*
set_view (\
    -0.794423044,    0.146095440,    0.589510679,\
     0.539068282,   -0.277501255,    0.795218229,\
     0.279770553,    0.949543118,    0.141702786,\
    -0.000452172,    0.000070915,  -92.294906616,\
    -0.594887733,   23.198966980,    7.417480946,\
  -689.462219238,  873.928894043,   20.000000000 )
scene F4, store, DNA bending.

sele resi 180-192 & CAP
show sticks, sele
scene F5, store, DNA-CAP binding.

scene F1

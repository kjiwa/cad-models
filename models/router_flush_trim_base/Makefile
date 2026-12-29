MODEL := router_flush_trim_base
include ../../common.mk

IMAGE_FLAGS := --render $(OPENSCAD_BACKEND) --colorscheme=Tomorrow
DRAWING_FLAGS := $(IMAGE_FLAGS) --projection=o -D Show_Dimensions=true
KNOB_DIR := ../knob

.PHONY: images

images: $(SCAD_FILE) $(KNOB_DIR)/knob.scad $(KNOB_DIR)/knob.json
	@mkdir -p images
	$(OPENSCAD) $(IMAGE_FLAGS) --camera=0,0,0,50,0,215,0 --autocenter --viewall --imgsize=1200,800 -o images/jig.png $(SCAD_FILE)
	$(OPENSCAD) $(DRAWING_FLAGS) -D 'Part="layout"' --camera=-8,120,0,0,0,90,640 --imgsize=1600,820 -o images/layout.png $(SCAD_FILE)
	$(OPENSCAD) $(DRAWING_FLAGS) -D 'Part="plate"' --camera=14,120,0,180,0,90,640 --imgsize=1600,880 -o images/plate-bottom.png $(SCAD_FILE)
	$(OPENSCAD) $(DRAWING_FLAGS) -D 'Part="plate"' --camera=0,5,3,90,0,90,180 --imgsize=1600,500 -o images/plate-side.png $(SCAD_FILE)
	$(OPENSCAD) $(IMAGE_FLAGS) -D 'Part="assembly"' --camera=0,0,0,65,0,300,0 --autocenter --viewall --imgsize=1400,900 -o images/assembly.png $(SCAD_FILE)
	$(OPENSCAD) $(IMAGE_FLAGS) -D 'Part="assembly"' --projection=o --camera=0,20,30,90,0,90,353 --imgsize=1600,933 -o images/assembly-side.png $(SCAD_FILE)
	$(OPENSCAD) $(IMAGE_FLAGS) -p $(KNOB_DIR)/knob.json -P Flush_Trim_Base_Handle --camera=0,0,0,65,0,25,0 --autocenter --viewall --imgsize=800,800 -o images/handle.png $(KNOB_DIR)/knob.scad

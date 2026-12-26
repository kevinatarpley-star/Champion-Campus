// Look-around views. Where a tour stop has one, a single path-traced picture wraps around the visitor.
// stop: [picture, first heading to the right, first tilt up, first heading on a tall phone screen],
// in radians from the stop's own heading. render/README.md has the steps for a new picture.
export const around={campus:['./pano/campus.jpg',0,-.33,0],entrance:['./pano/entrance.jpg',0,.05,0],strip:['./pano/strip.jpg',0,.02,0],trail:['./pano/trail.jpg',0,-.14,0],headquarters:['./pano/headquarters.jpg',.08,.2,.12],pool:['./pano/pool.jpg',0,.12,-.02],commons:['./pano/commons.jpg',0,.07,0]};
// Where each picture was taken: the eye in metres (x east, y up, z south) and the way it faces (0 is
// north, right is positive). render/pano.py has the same numbers and render/logic.cjs compares them.
export const places={campus:[66,66,146,-.3608],entrance:[46,1.64,447,-.36],strip:[-136.575,1.64,381.4,-.09],trail:[266.4,10.805,247.4,3.02],headquarters:[-9.5,1.64,-15.34,.395],pool:[.45,1.64,14.3,-3.101],commons:[0,1.64,9.68,0]};
// Where a visitor can step to from each picture. The arrows on the ground and the name pins point there.
export const ways={campus:'headquarters commons strip trail entrance',entrance:'trail strip campus',strip:'entrance campus',trail:'entrance campus',headquarters:'commons campus',pool:'commons',commons:'headquarters pool'};
// Standing places between the tour stops: name them here and give them a picture, a place and ways above. They
// are not in the row of pictures. A visitor comes to them by the arrows.
export const spots={};

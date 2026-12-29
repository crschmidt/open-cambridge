import json
p='building-models/work/252/spec.json'; old=json.load(open(p)); f=json.load(open('building-models/work/252/facts.json'))
ph=f['photos'][0]
at=-12.6; parts=[
 dict(type='mass',name='A',area=[at,12.9,-17.5,17.5],top={'planes':[[.704,0,22.2],[-.732,0,22.2]]},material='wood',roof='roof',overhang=[1.3,.8,.8,.8],note='gable along the street',**{'from':'laser'}),
 dict(type='mass',name='back dormer',area=[1.5,12.9,-9.6,6.4],top={'planes':[[-.236,0,21.96]]},material='wood',roof='roof',overhang=[0,.7,.4,.4],note='wide low-pitched dormer across the back',**{'from':'laser'}),
 dict(type='block',name='door canopy',area=[-15,at,-4.2,4.0],z=[7.95,8.65],material='trim',**{'from':'photo'}),
 dict(type='door',name='entry door',wall='front',at=at,box=[-1.3,1.35,.6,7.3],**{'from':'photo'}),
 dict(type='door',name='garage door right',wall='front',at=at,box=[-13.8,-5.05,.1,7.3],glass_from=.92,**{'from':'photo'}),
 dict(type='door',name='garage door left',wall='front',at=at,box=[5.0,13.8,.1,7.3],glass_from=.92,**{'from':'photo'}),
]
for side,s in(('right',-1),('left',1)):
    for i in range(4):
        a=5.72+2*i; b=a+1.38; box=sorted((s*a,s*b))
        seen=(side=='right' and i in(0,2)) or (side=='left' and i in(0,1))
        parts.append(dict(type='window',name=f'garage door {side} pane {i+1}',wall='front',at=at-.05,box=[*box,6.0,6.87],style='casement',trim='none',**{'from':'photo' if seen else 'guess'}))
for i,(a,b,src) in enumerate(((8.65,11.15,'photo'),(3.65,6.18,'photo'),(-6.1,-3.52,'photo'),(-11.15,-8.64,'photo'))):
    parts+= [dict(type='coping',name=f'skylight frame {i+1}',area=[-10.55,-6.85,a,b],top={'planes':[[.704,0,22.45]]},thick=.4,material='frame',**{'from':src}),
             dict(type='coping',name=f'skylight {i+1}',area=[-10.35,-7.05,round(a+.2,2),round(b-.2,2)],top={'planes':[[.704,0,22.52]]},thick=.4,material='glass',**{'from':src})]
spec=dict(title='15 Chalk St, rear building',
 notes=['Rear garage building behind the house at 15 Chalk St (row 4338). The canopy over its door is as wide as the bump on the front of the City footprint, and the eave and ridge heights in the photo agree with the laser.',
  f"The front was measured in a saved copy of an assessor photo on a contributor's site, then entered in feet: {ph['url']} (SHA-256 {ph['sha256']}, date unknown). No corner of this building is in the photo. The camera was solved outside the kit from the roof corners and wall edges of the house in front, plus this building's own ridge, eave, canopy ends and floor line. Those points miss by a median of about 4 px of 4000. Feature positions could be off by about half a foot.",
  "The assessor record describes the house in front, not this building."],
 unresolved=['No photo shows the left, right and back walls. They are drawn plain, not seen to be blank. The back dormer probably has windows.',
  'The far edge of each garage door is hidden or cut off. The 8.8 ft width is estimated from the spacing of the panes. A parked car hides the lower part of the left door.',
  'Four of the eight garage door panes were seen. The others repeat their spacing.',
  'The entry door is in shadow. Its glazed upper half is an estimate.','The left edge of the leftmost skylight is hidden. Its width copies the others. There may be more skylights outside the photo.',
  'The side walls are taken as 0.8 ft inside the City outline, which follows the roof.'],
 colors=dict(wood='#5f615c',trim='#cfc7b7',frame='#3a3a3c',door='#5a3a30',roof='#5f5d66'),
 paint=[{'on':'A','z':[-5,.45],'color':'#cfc7b7','wall':'front'}],
 blank=['left A','right A','back A'],photos={},parts=parts,fill=False,stoop=False,corners=old.get('corners',{}))
json.dump(spec,open(p,'w'),indent=1)

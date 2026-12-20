"""The written guides that go with the YouTube videos, newest first. Only add a full pattern here if it is Crochetto's own,
or its designer has agreed. Blocks: ('h',title) ('p',text) ('ul',[..]) ('ol',[..]) ('steps',title,[(label,text)]) ('note',text) ('table',heads,rows) ('svg',svg,caption)"""
from math import cos, sin, pi
def half():
    out=''; n=[6,12,18,24,30,36]; col=['#2f4a38','#6d8a5f']
    for i in range(6,0,-1): r=i*28; out+=f'<path d="M{200-r} 20A{r} {r} 0 0 0 {200+r} 20Z" fill="{col[i%2]}"/>'
    out+='<path d="M28 20A172 172 0 0 0 372 20" fill="none" stroke="#fff8ec" stroke-width="7" stroke-dasharray="9 5"/>'
    for i in range(1,7): out+=f'<text x="200" y="{20+i*28-9}" text-anchor="middle" font-size="15" font-weight="700" fill="#fff8ec">{n[i-1]}</text>'
    return f'<svg viewBox="0 0 400 212" role="img" aria-label="A half circle of six rows with 6, 12, 18, 24, 30 and 36 stitches">{out}</svg>'
def star():
    pts=''
    for k in range(5):
        a=-pi/2+k*2*pi/5; x,y=100+74*cos(a),100+74*sin(a); b,c=a-.36,a+.36
        pts+=f'<path d="M{100+26*cos(b):.0f} {100+26*sin(b):.0f}L{x:.0f} {y:.0f}L{100+26*cos(c):.0f} {100+26*sin(c):.0f}Z" fill="#e0a63a" stroke="#8a5f22" stroke-width="3" stroke-linejoin="round"/><text x="{100+52*cos(a):.0f}" y="{105+52*sin(a):.0f}" text-anchor="middle" font-size="14" font-weight="700" fill="#2b1a10">{k+1}</text>'
    return f'<svg viewBox="0 0 200 200" style="max-width:240px" role="img" aria-label="A star with five points around a ring">{pts}<circle cx="100" cy="100" r="26" fill="#e0a63a" stroke="#8a5f22" stroke-width="3"/><circle cx="100" cy="100" r="5" fill="#2b1a10"/></svg>'

TREE_STEPS=[('Start','With green yarn, make a magic ring and ch 2. The ch 2 never counts as a stitch in this pattern.'),('Row 1','6 dc in the ring. Pull the ring closed. (6)'),('Row 2','ch 2, turn, 2 dc in each st. (12)'),('Row 3','ch 2, turn, (1 dc in next st, 2 dc in next st) 6 times. (18)'),('Row 4','ch 2, turn, (1 dc in next st, 2 dc in next st, 1 dc in next st) 6 times. (24)'),('Row 5','ch 2, turn, (1 dc in each of next 3 sts, 2 dc in next st) 6 times. (30)'),('Row 6','ch 2, turn, (1 dc in each of next 2 sts, 2 dc in next st, 1 dc in each of next 2 sts) 6 times. (36)'),('Finish','ch 1, cut the yarn and pull it through. Weave both tails into the back.')]
EDGE=[('Join','Join white yarn in the first stitch of row 6.'),('Edge','(ch 1, sl st in next st) across to the last stitch. Crochet over the white tail as you go.')]
TRUNK=[('Join','Count from right to left along the bottom of the folded tree and join brown yarn in the 6th stitch.'),('Trunk','ch 2, 1 dc in the same st, 1 dc in each of the next 3 sts. (4)'),('Finish','ch 2, sl st in the same place as the last dc. Cut the yarn and hide the tail at the back.')]
STAR=[('Ring','With yellow yarn, make a magic ring.'),('Point','ch 2, sl st in the second ch from the hook, sl st into the ring. That is one point.'),('Repeat','Make 5 points in total, then sl st into the ring once more.'),('Finish','Cut the yarn, pull the ring closed and tie the two tails together at the back.')]
TREE_NEED=['4-ply cotton yarn in green, white, brown and yellow','2.5 mm crochet hook','Yarn needle and scissors','Craft glue with a thin nozzle','Small decorations, such as tiny bows or beads','A keyring']
KEY=[('X','Single crochet (sc)'),('V','Increase: 2 sc in one stitch'),('A','Decrease: 2 stitches into one'),('W','3 sc in one stitch'),('T','Half double crochet (hdc)'),('TV','Half double increase: 2 hdc in one stitch'),('CH','Chain'),('K','Skip a stitch'),('MR','Magic ring'),('BLO','Work into the back loop only'),('FLO','Work into the front loop only')]
READ=[('6X','6 single crochet, one in each stitch. Uses 6 stitches, gives 6.'),('6V','An increase in each of 6 stitches. Uses 6, gives 12.'),('(X, V) x 6','1 sc, then an increase, 6 times. Uses 12, gives 18.'),('(2X, A) x 6','2 sc, then a decrease, 6 times. Uses 24, gives 18.'),('W','3 sc in the same stitch. Uses 1, gives 3. You meet it at the ends of ovals.')]
FLOWER=[('Round 1','In a magic ring, (ch 2, 2 dc, ch 2, sl st into the ring) 5 times. That makes 5 petals.'),('Finish','Pull the ring closed, cut the yarn and leave a 15 cm tail for sewing. Add a yellow knot or small bead in the middle.')]
CORD=[('Cord','ch 50, or until the chain goes around the neck with about 8 cm left over on each side.'),('Finish','Cut the yarn and pull it through. Tie a small knot at each end and trim.')]

HEAD=[('Round 1','6 sc in a magic ring. (6)'),('Round 2','inc in each st. (12)'),('Round 3','(sc, inc) 6 times. (18)'),('Round 4','(sc, inc, sc) 6 times. (24)'),('Round 5','(3 sc, inc) 6 times. (30)'),('Rounds 6 to 10','sc in each st. (30)'),('Round 11','(4 sc, dec) 5 times. (25)'),('Round 12','7 sc, (dec, sc) 4 times, 6 sc. (21)'),('Rounds 13 and 14','sc in each st. (21)'),('Change color','Change to white. Work rounds 15 to 18 in the back loops only.'),('Round 15','(3 sc, inc, 3 sc) 3 times. (24)'),('Round 16','(sc, dec, sc) 6 times. (18)'),('Round 17','(sc, dec) 6 times. Stuff the head. (12)'),('Round 18','6 dec. Close the hole. (6)')]
SBODY=[('Round 1','6 sc in a magic ring. (6)'),('Round 2','Back loops: inc in each st. (12)'),('Round 3','(sc, inc) 6 times. (18)'),('Round 4','Back loops: (sc, inc, sc) 6 times. (24)'),('Round 5','(3 sc, inc) 6 times. (30)'),('Rounds 6 to 10','sc in each st. Rounds 6, 8 and 10 in the back loops, rounds 7 and 9 in both loops. (30)'),('Round 11','(3 sc, dec) 6 times. (24)'),('Round 12','Back loops: (sc, dec, sc) 6 times. (18)'),('Round 13','(sc, dec) 6 times. Stuff the body. (12)'),('Round 14','Back loops: 6 dec. Leave a long tail to sew the body to the head. (6)')]
WOOL=[('On the head','Join white yarn in a free front loop. (ch 5, sl st in the next front loop) all the way around, on every white round.'),('On the body','Do the same in the free front loops you left on the body, until every loop is used.')]
ARMS=[('Round 1','6 sc in a magic ring. (6)'),('Round 2','inc in each st. (12)'),('Round 3','6 dec. (6)'),('Round 4','3 dec. (3)'),('Finish','Close the top, then ch 10 for the thin arm. Leave a long tail for sewing.')]
LEGS=[('Round 1','6 sc in a magic ring. (6)'),('Round 2','inc in each st. (12)'),('Round 3','sc in each st. (12)'),('Round 4','6 dec. (6)'),('Round 5','3 dec. (3)'),('Finish','Close the top, then ch 10 for the thin leg. Leave a long tail for sewing.')]
EARS=[('Round 1','6 sc in a magic ring. (6)'),('Round 2','inc in each st. (12)'),('Round 3','(sc, inc) 6 times. (18)'),('Rounds 4 to 6','sc in each st. (18)'),('Round 7','(sc, dec) 6 times. (12)'),('Round 8','6 dec. Leave a tail for sewing. (6)')]
EYES=[('White part','3 sc in a magic ring, with white yarn. Pull the ring closed and leave a tail.'),('Pupil','Add a small black bead or safety eye in the middle.')]
SHEEP_NEED=['Yarn in one main color for the face, ears, arms and legs','White yarn for the wool and the eyes','A crochet hook that makes tight stitches with your yarn','2 small black beads or safety eyes','Toy stuffing','A stitch marker, yarn needle and scissors']

VIDEOS=[
dict(slug='crochet-sheep-pattern',id='bpZA3pfvSTg',short=True,photo=True,img='crochet-sheep',name='Crochet sheep with a loopy coat',line='Chubby, woolly and easy to recolor',
 title='Crochet sheep with a loopy wool coat',desc='The full written pattern for the crochet sheep in our video: head, body, arms, legs, ears and eyes, with stitch counts for every round and a free PDF.',
 lead='Long ears, surprised eyes and a coat made of little chain loops. Here is the whole pattern from the video, round by round.',
 facts=[('Level','Easy to intermediate'),('Video','15 seconds'),('Pieces','Head, body, 2 arms, 2 legs, 2 ears, 2 eyes')],
 blocks=[('h','Meet the sheep'),
 ('p','This sheep looks busier than it is. Under the wool there is a plain ball for the body and a plain ball for the head. The curls come last: short loops of chain stitches, worked into loops you left free on purpose.'),
 ('p','The arms and legs are small balls on a thin chain, so they dangle. The ears are long and soft and sit low on the head. Put the two eyes close together and it looks like it has just heard some very big news.'),
 ('svg','<img src="../img/crochet-sheep-colors.webp" alt="Four crochet sheep in gift boxes, in green, blue, pink and brown" width="900" height="1200" loading="lazy" style="border-radius:14px;max-width:520px;width:100%;margin:auto">','The same pattern in green, blue, pink and brown. Only the main color changes.'),
 ('h','What you need'),('ul',SHEEP_NEED),
 ('p','Our pattern does not ask for one exact yarn. Use any smooth yarn you like, and the same thickness for both colors. Choose a hook 1 to 2 mm smaller than the yarn label says, so the stuffing does not show. Thicker yarn gives a bigger sheep.'),
 ('h','Words used in this pattern'),
 ('table',('Short form','What to do, in US terms'),[('sc','Single crochet'),('inc','Increase: 2 sc in the same stitch'),('dec','Decrease: crochet 2 stitches together'),('ch','Chain'),('sl st','Slip stitch'),('Back loop','The half of the stitch that is further away from you'),('Front loop','The half of the stitch that is closer to you')]),
 ('p','Work in a spiral and do not join the rounds. Put a marker in the first stitch and move it up each time. The number in brackets is how many stitches you should have at the end.'),
 ('h','The one trick that makes the wool'),
 ('p','Every stitch has two loops on top. On most white rounds you crochet into the back loop only. The front loop stays empty on the outside, like a tiny handle. When the piece is finished, you go back and fill every handle with a loop of 5 chains. That is the whole coat.'),
 ('p','So if you forget to work a round in the back loops, there is nowhere to put the wool. Check this before you go on to the next round.'),
 ('h','Crochet the pieces'),
 ('steps','Head (make 1, start with the main color)',HEAD),
 ('note','Using safety eyes? Put them in before you stuff and close the head. Beads can be sewn on at the end.'),
 ('steps','Body (make 1, white)',SBODY),
 ('steps','Wool',WOOL),
 ('steps','Arms (make 2, main color)',ARMS),
 ('steps','Legs (make 2, main color)',LEGS),
 ('steps','Ears (make 2, main color)',EARS),
 ('steps','Eyes (make 2, white)',EYES),
 ('p','Do you want bigger eyes, like a very surprised sheep? Work more than 3 stitches into the ring. Make both eyes the same.'),
 ('h','Put it together'),
 ('ol',['Finish the wool on the head and body before you sew anything. It is easier to hold the pieces one at a time.','Sew the body to the head with the long tail. Go around twice, so the head does not wobble.','Flatten the ears, fold each one a little at the top, and sew them just under the edge of the white wool.','Pin the eyes close together, right under the wool. Look at the face from the front, then sew them on.','Sew the arms to the sides, near the top of the body, and the legs underneath. Hide the ends inside the body.','For pink cheeks, rub on a little powder blush with a cotton bud.']),
 ('h','If something looks wrong'),
 ('table',('What you see','What to do'),[('The stuffing shows','Use a smaller hook. The wool hides a lot on the body, but not on the face.'),('There are bald spots','Look for a front loop you skipped and add a loop of 5 chains.'),('The wool looks messy','Keep the chains the same size. Pull each loop gently down when you finish a round.'),('The head falls forward','Put more stuffing at the neck and sew around it again.'),('The count is wrong in round 12','It should be 7 sc, then (dec, sc) 4 times, then 6 sc. You end with 21.')]),
 ('h','Make it yours'),
 ('ul',['<strong>Change the color:</strong> pink, green, blue and brown are all in our video. Black or grey looks like a classic sheep.','<strong>Softer coat:</strong> use 4 chains for short curls, or 7 for long ones.','<strong>Bag charm:</strong> use thin yarn and sew a key loop firmly into the top of the head.','<strong>A gift:</strong> lay it in a box with tissue paper and a small card, as in the video.']),
 ('h','Questions people ask'),
 ('p','<strong>Can a beginner make it?</strong> Yes, if you can already crochet in rounds. New to that? Learn the magic ring and the decrease on our <a href="../stitches.html">stitches page</a> first.'),
 ('p','<strong>Can I sell the sheep I make?</strong> Yes, you can sell the ones you crochet by hand. Please do not resell the pattern or the PDF.'),
 ('p','<strong>Is it safe for a small child?</strong> Not with beads or safety eyes, and the loops can catch little fingers. For children under three, leave out the beads, embroider the eyes and skip the wool loops.')],
 dl=dict(title='Crochet sheep with a loopy coat',file='crochetto-crochet-sheep',what='The full pattern: materials, every round with stitch counts, the wool, and how to put it together',blocks=[('h','You need'),('ul',SHEEP_NEED),('p','US terms. sc = single crochet, inc = 2 sc in one stitch, dec = 2 stitches together, ch = chain, sl st = slip stitch. Back loop = the half of the stitch further away from you. Work in a spiral. Numbers in brackets are stitch counts.'),('steps','Head (make 1, start with the main color)',HEAD),('steps','Body (make 1, white)',SBODY),('steps','Wool',WOOL),('steps','Arms (make 2)',ARMS),('steps','Legs (make 2)',LEGS),('steps','Ears (make 2)',EARS),('steps','Eyes (make 2)',EYES),('p','<strong>Put it together.</strong> Sew the body to the head. Sew the ears under the edge of the wool, the eyes close together below it, the arms to the sides and the legs underneath. Keep beads and small parts away from children under three.')])),
dict(slug='christmas-tree-keychain',id='pHBYBn7c-aY',short=False,photo=True,made='The photo is from our video. We wrote the guide with the help of AI tools, and the small diagrams are drawn on a computer.',img='photo-tree',name='Christmas tree keychain',line='A half circle that folds into a tree',
 title='How to crochet a Christmas tree keychain',desc='A full written guide to our Christmas tree keychain video: every row with stitch counts, the lace edge, the trunk, the star, and fixes for common mistakes.',
 lead='One half circle, one fold, and you have a Christmas tree. Watch the video first, then use this guide to check every row.',
 facts=[('Level','Beginner'),('Video','8 min 48 s'),('Hook','2.5 mm'),('Yarn','4-ply cotton')],
 blocks=[('h','Why this little tree is a good first project'),
 ('p','Most Christmas trees in crochet are cones. They need stuffing, rounds and sewing. This one is flat. You crochet half a circle in six short rows, add a white lace edge, then fold the piece so the edge falls across the front like garlands of snow.'),
 ('p','You will practise three things that come back in almost every pattern: the magic ring, the double crochet and the increase. The whole tree is 126 double crochets in green. If one row goes wrong, you only lose a few minutes.'),
 ('p','It does not have to be a keychain. Put a pin on the back and it is a brooch. Add a loop of yarn and it hangs on the tree. Glue it to a card and it becomes the present.'),
 ('h','What you need'),('ul',TREE_NEED),
 ('p','Choose a smooth cotton for your first tree. Fluffy yarn looks lovely, but it hides the stitches you need to count. If your yarn is thicker than 4-ply, take the hook size printed on its label. The pattern stays the same and the tree grows.'),
 ('p','In the video we use a glue that dries slowly. That is useful for beginners, because you can still move the star or a bow if it lands in the wrong place.'),
 ('h','Before you start: three things to know'),
 ('ul',['<strong>The pattern uses US terms.</strong> A US double crochet is called a treble in the UK.','<strong>You work in rows, not rounds.</strong> After each row you chain 2 and turn your work over. Do not join the ends, or you will get a full circle.','<strong>The chain 2 is not a stitch.</strong> Put your first double crochet in the very first stitch, right below the chain. Skipping it is the most common mistake in this pattern.']),
 ('h','Crochet the tree'),('p','The number in brackets is how many stitches you should have at the end of the row. Count before you turn. It takes ten seconds and saves you from undoing two rows later.'),
 ('steps','The green half circle',TREE_STEPS),
 ('svg',half(),'The six rows and their stitch counts. Each row adds 6 stitches.'),
 ('p','Do you see the rhythm? Every row grows by exactly six. So if you forget where you are, count your stitches and divide by six. Twenty-four stitches means you have finished row 4.'),
 ('p','In row 4 and row 6 the increase sits in the middle of the group, not at the end. That small shift keeps the increases from stacking on top of each other, so the curve stays round and does not turn into corners.'),
 ('steps','The white lace edge',EDGE),
 ('p','Keep this edge loose. If the slip stitches are tight, the half circle curls up and is harder to fold. When in doubt, go up half a hook size just for the white yarn.'),
 ('h','Fold it into a tree'),
 ('p','Lay the piece with the back facing you. Fold the left side up and the right side down, so the white edges cross the front at different heights. The magic ring becomes the tip of the tree. Then glue the folded parts in place.'),
 ('p','Folding is much easier to see than to read. <a href="https://www.youtube.com/watch?v=pHBYBn7c-aY&amp;t=364s" rel="noopener">Watch the fold at 6:04</a>, pause, and practise it before you open the glue. Hold it with a clip for a few minutes and it will stay.'),
 ('steps','The trunk',TRUNK),('steps','The star',STAR),
 ('svg',star(),'Five small points around one ring.'),
 ('h','Put it together'),
 ('ol',['Put a drop of glue in the small dip behind the star and press it on the tip of the tree.','Place the decorations without glue first. Move them until you like the picture, then glue them one by one.','Let everything dry completely before you add the keyring. Follow the drying time on your glue.','Open the keyring with your nail or a flat tool and push it through a stitch near the tip, not through the glued star.']),
 ('h','If something looks wrong'),
 ('table',('What you see','Why it happens','What to do'),[('The edge is wavy','Too many stitches, or very loose ones','Count the last row. It should be 36. If the count is right, use a smaller hook.'),('The piece curls into a cup','Too few increases, or tight stitches','Check that every row grew by 6. If it did, use a larger hook.'),('One side leans','The first or last stitch of a row was missed','Put a marker in the first stitch of each row.'),('There is a hole in the middle','The magic ring opened','Pull the starting tail again, then sew it through the ring twice.'),('The trunk is off center','It was joined too early or too late','Fold the tree in half to find the middle and place the 4 stitches around it.')]),
 ('h','Make it yours'),
 ('ul',['<strong>Snowy tree:</strong> work row 6 in white and the edge in green.','<strong>Striped tree:</strong> change the green every two rows.','<strong>Bigger tree:</strong> add a row 7 with (1 dc in each of next 5 sts, 2 dc in next st) 6 times for 42 stitches.','<strong>Garland:</strong> make five trees and join them on one long chain.','<strong>No glue:</strong> sew the fold, the star and the decorations with matching yarn. It takes longer and survives a wash.']),
 ('h','Questions people ask'),
 ('p','<strong>Can I sell the trees I make?</strong> Yes. You can sell the trees you crochet by hand. Please do not resell the written pattern or the PDF.'),
 ('p','<strong>Can a child have one?</strong> Not a small child. The decorations, star and keyring can come off and be swallowed. Keep it away from children under three.'),
 ('p','<strong>Can I wash it?</strong> A glued tree should only be wiped with a damp cloth. A sewn cotton tree can be washed gently by hand.'),
 ('p','<strong>I am left-handed. Does it work?</strong> Yes. Work every row in the same order. Your piece will be a mirror image, so count for the trunk from left to right.')],
 dl=dict(title='Christmas tree keychain',file='crochetto-christmas-tree-keychain',what='The full pattern: materials, all 6 rows with stitch counts, the edge, trunk and star, plus both drawings',blocks=[('h','You need'),('ul',TREE_NEED),('p','US terms. dc = double crochet, sl st = slip stitch, ch = chain, st = stitch. The ch 2 does not count as a stitch. Numbers in brackets are stitch counts.'),('steps','The green half circle',TREE_STEPS),('svg',half(),''),('steps','The white lace edge',EDGE),('p','<strong>Fold.</strong> With the back facing you, fold the left side up and the right side down. Glue the folded parts.'),('steps','The trunk',TRUNK),('steps','The star',STAR),('svg',star(),''),('p','<strong>Finish.</strong> Glue on the star and decorations, let them dry, then add a keyring near the tip. Keep away from children under three.')])),

dict(slug='cat-keychain-fish-bag',id='QYMnZRDD--s',short=True,photo=True,made='The photo is from our video. We wrote the guide with the help of AI tools.',img='photo-cat',name='Cat keychain with a fish bag',line='A fluffy tuxedo cat and its tiny pink fish',
 title='A crochet cat keychain with its own fish bag',desc='Meet the fluffy tuxedo cat from our video, learn to read the pattern codes at the end, and get tips for tiny parts, fluffy yarn and faces.',
 lead='A black and white cat, a lace bow, a studded collar, and a pink fish it wears like a bag. Here is how to read its pattern and get the small parts right.',
 facts=[('Level','Intermediate'),('Video','13 seconds'),('Pattern design','Zhi Xiaoli (织小礼)')],
 blocks=[('h','Meet the cat'),
 ('p','The cat in this video fits in your palm. Its body is black and fluffy, with a white stripe that runs down the forehead and opens into a white muzzle. The cheeks are lightly pink. A black lace bow sits behind the neck, a collar with gold studs sits in front, and across its chest hangs the best part: a pink fish with a stitched fin and a tiny eye.'),
 ('p','It looks like one complicated toy. It is really seven simple ones: ears, head, feet, arms, tail, body and fish. Each part uses stitches you may already know. The skill is in making them small and putting them in the right place.'),
 ('note','The pattern was designed by Zhi Xiaoli (织小礼) and is shown at the end of the video. We do not copy it here, because it is the designer’s work. Pause the video to read it, and use this guide to understand every code.'),
 ('h','Read the pattern codes'),
 ('p','Many patterns from China and Japan use single letters instead of words. It looks strange for five minutes. After that, it is faster than English, because one line fits a whole round.'),
 ('table',('Code','What it means, in US terms'),KEY),
 ('p','A line usually has three parts: the round number, what to do, and how many stitches you have at the end. These examples are not from the cat. They are here so you can practise.'),
 ('table',('You read','You do'),READ),
 ('p','Always check the last number. If the line says 18 and you have 17, look for a missed increase now. On a toy this small, one missing stitch moves the whole face.'),
 ('h','The best order to work in'),
 ('ol',['<strong>Small parts first.</strong> Make the ears, feet and arms while your hands are fresh. They are fiddly, and it feels good to have them done.','<strong>Then the head.</strong> Place the eyes before you close it. Stuff it firmly, so the cheeks stay round.','<strong>Then the tail and body.</strong> Stuff the tail only lightly, so it can bend.','<strong>The fish last.</strong> It is flat and quick, a nice reward at the end.','<strong>Pin before you sew.</strong> Put every part in place with pins and look at the cat from the front, the side and above. Sew only when you like all three.']),
 ('h','How to work with fluffy yarn'),
 ('p','Fluffy yarn makes the cat look like a real cat. It also hides your stitches. These habits help:'),
 ('ul',['Feel for the next stitch with your finger instead of looking for it.','Use a marker in the first stitch of every round, without exception.','Work in good light, with a pale cloth under dark yarn.','Crochet the part once in smooth yarn first. You learn the shape, and the fluffy one goes twice as fast.','Do not undo a row by pulling hard. Fluffy fibres lock together. Pull slowly, and cut the tangled hairs if you must.','When the toy is finished, brush it gently with a clean, soft toothbrush to lift the fibres out of the stitches.']),
 ('h','A face that looks sweet'),
 ('p','The face decides everything. Small changes matter more than perfect stitches.'),
 ('ul',['Put the eyes low, around the middle of the head or a little below it.','Leave space between them. Wide-set eyes look young and gentle.','Keep the nose very close to the eye line, with one short vertical stitch under it.','Rub a little powder blush on the cheeks with a cotton bud. Start with almost nothing. You can add more, but you cannot take it away.']),
 ('h','Dress it up'),
 ('p','The bow is lace ribbon, not crochet. Fold a short piece into a loop, stitch through the middle and sew it behind the neck. The collar is a thin strip with gold studs. A piece of ribbon with three beads gives the same look.'),
 ('p','To wear the fish like a bag, sew a thin cord to its top edge and pass it over one shoulder. Fix it with one hidden stitch at the back so it does not slide off your keys.'),
 ('h','Make it last on your keys'),
 ('ul',['Sew the key loop through the top of the head several times, and anchor the thread deep inside, not just in the surface.','Pull each sewn part gently. If it moves, sew it again.','Use a swivel clasp, so the cat can turn without twisting the yarn.','Clean it with a damp cloth. Fluffy yarn can mat in a washing machine.']),
 ('h','Questions people ask'),
 ('p','<strong>Is this good for a beginner?</strong> Try it as your third or fourth toy. If you are new, start with our <a href="../patterns/button-eye-kitty.html">button-eye kitty</a>. It is one ball and two ears.'),
 ('p','<strong>Can I change the colors?</strong> Of course. An orange cat, a grey cat or your own cat all work. Keep the muzzle light so the face stays easy to read.'),
 ('p','<strong>Is it a toy for children?</strong> No. It has beads, studs, small eyes and a metal ring. Keep it as a bag charm and away from children under three.')],
 dl=dict(title='Pattern codes and toy checklist',file='crochetto-pattern-codes-and-toy-checklist',what='The pattern code key, practice examples and a checklist for small toys. The cat pattern itself is in the video and belongs to its designer',blocks=[('p','Use this page next to any toy pattern that is written in letters, such as the cat at the end of our video. The cat was designed by Zhi Xiaoli (织小礼).'),('h','Pattern codes'),('table',('Code','Meaning, in US terms'),KEY),('h','Practice lines'),('table',('You read','You do'),READ),('steps','Checklist for a small toy',[('Count','Stitch count checked at the end of every round'),('Eyes','Placed before the head is closed, at the same height'),('Stuffing','Head firm, body medium, tail light'),('Pins','All parts pinned and checked from the front, side and above'),('Sewing','Every part pulled gently to test it'),('Loop','Key loop anchored deep inside the head'),('Safety','Kept away from children under three if it has beads, studs or a ring')])])),

dict(slug='pig-in-a-pink-hoodie',id='tSlrk0uEAJY',short=True,photo=True,made='The photo is from our video. We wrote the guide with the help of AI tools.',img='photo-pig',name='Little pig in a pink hoodie',line='The coziest piggy, with a flower on one ear',
 title='A tiny crochet pig in a fluffy pink hoodie',desc='Meet the little pig from our video, with tips for crocheting fluffy clothes, plus our own free flower and bow cord to dress up any small toy.',
 lead='A pale little pig, a fluffy pink hood with round ears, a white bow and one flower. Here is how to get that cozy look, with two small extras you can make tonight.',
 facts=[('Level','Intermediate'),('Video','20 seconds'),('Free extras','Flower and bow cord')],
 blocks=[('h','Meet the piggy'),
 ('p','This pig is smaller than the ball of yarn next to it. Its face and feet are smooth and pale, almost white, with pink cheeks and a round pink nose. Everything else is fluff: a pink hood with two round ears, a soft hoodie down to the hips, and a white cord tied in a bow under the chin. One ear wears a tiny flower.'),
 ('p','The charm comes from contrast. Smooth skin next to fluffy clothes. If the whole pig were fluffy, you would lose the face. If everything were smooth, you would lose the hug.'),
 ('note','The handwritten pattern at the end of the video belongs to its maker, so we do not copy it here. Below you will find our own tips and two small patterns of our own.'),
 ('h','Choose two yarns that are different'),
 ('ul',['<strong>For the body:</strong> a smooth cotton or acrylic in pale pink or cream. Smooth yarn shows the nose and eyes clearly.','<strong>For the hoodie:</strong> a fluffy yarn, such as a soft chenille or a brushed yarn. Pick a pink two shades darker than the body.','<strong>For the cord and flower:</strong> a thin, smooth white yarn. Thin yarn makes small details look neat.']),
 ('p','Buy the fluffy yarn in person if you can. Rub it between your fingers. If hairs come off in the shop, they will come off on your pig too.'),
 ('h','Why the hoodie is a separate piece'),
 ('p','Clothes on a toy this small are easier to crochet on their own and put on at the end. You can try the hood on the head while you work, and undo a row if it is too tight. You can also make a second outfit later.'),
 ('p','A hood is simply a cup that is a little bigger than the head. To design your own, crochet a flat circle in the fluffy yarn until it covers the top of the head. Then stop increasing and work straight down. When you reach the cheeks, leave a gap for the face and continue in rows. Try it on after every second row.'),
 ('h','Crochet with fluffy yarn without losing your mind'),
 ('ul',['Go up one hook size from the label. Fluffy yarn needs room.','Work into the spaces between stitches if you cannot find the loops. Nobody will see it.','Count out loud and write each round down. You cannot count fluffy rounds afterwards.','Join a new ball with a long tail and crochet over it. Knots in fluffy yarn come undone.']),
 ('h','Free extra 1: the ear flower'),
 ('p','This is our own tiny flower. It fits a toy’s ear, a hair clip or the corner of a gift. Use thin white cotton and a 2 to 2.5 mm hook.'),
 ('steps','Ear flower',FLOWER),
 ('p','If the petals curl, pull them flat with your fingers and press them under a heavy book overnight.'),
 ('h','Free extra 2: the bow cord'),
 ('p','The white bow looks like ribbon, but a simple chain does the job and never frays.'),
 ('steps','Bow cord',CORD),
 ('p','Pass the cord through the neck edge of the hood with a yarn needle, going over and under every two stitches. Tie the bow in front. For a toy that will travel, sew one hidden stitch through the knot.'),
 ('h','Get the little face right'),
 ('ul',['The nose is the star. Make it a clear pink oval and sew it slightly above the middle of the face opening.','Put the eyes level with the top of the nose, not above it.','Add the blush after the hood is on, so you see how much cheek is showing.','Show less face than you think. A hood pulled a little low looks cozier.']),
 ('h','If something looks wrong'),
 ('table',('What you see','What to do'),[('The hood slides off','Add the cord and pull it in, or sew two hidden stitches at the back of the neck.'),('The hood looks like a helmet','It is too stiff. Use a larger hook.'),('The pig falls forward','The head is heavy. Put more stuffing in the bottom and make the feet wider.'),('The ears disappear in the fluff','Stuff them lightly and sew them on the corners of the hood, further out than feels natural.')]),
 ('h','Questions people ask'),
 ('p','<strong>What should I crochet first if I have never made a toy?</strong> Our <a href="../patterns/pocket-mushroom.html">pocket mushroom</a>. It has two pieces and teaches you everything a pig needs: increasing, decreasing, stuffing and sewing.'),
 ('p','<strong>Can I wash it?</strong> Spot clean it with cool water and a little soap. Hot water and rubbing can mat the fluff.'),
 ('p','<strong>Is it safe for a baby?</strong> Not with a cord, a flower and bead eyes. For a young child, embroider the eyes and leave off the cord and flower.'),
 ('p','<strong>What is its name?</strong> We are still deciding. Tell us your idea in the comments on YouTube.')],
 dl=dict(title='Ear flower and bow cord for small toys',file='crochetto-flower-and-bow-for-toys',what='Our own patterns for the ear flower and the bow cord, with tips for fluffy yarn. The pig pattern itself is in the video and belongs to its maker',blocks=[('p','Two small extras for any toy. US terms. ch = chain, dc = double crochet, sl st = slip stitch.'),('h','You need'),('ul',['Thin white cotton yarn, a few metres','A little yellow yarn or a small bead','2 to 2.5 mm hook, yarn needle and scissors']),('steps','Ear flower',FLOWER),('steps','Bow cord',CORD),('h','Tips for fluffy yarn'),('ul',['Go up one hook size from the label.','Count out loud and write down each round.','Use a marker in the first stitch of every round.','Try clothes on the toy after every second row.']),('p','Keep cords, beads and flowers away from children under three.')])),
]

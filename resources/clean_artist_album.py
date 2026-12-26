import urllib.parse

albums_raw= \
"""
Belly Star
jane's addiction ritual de lo habitual
wet leg wet leg
U2 Joshua Tree
pixies doolittle
"""
songs_raw = \
"""
"Good Old War Tell Me What You Want From Me
Rolling Stones Waiting on a Friend
Common The Light
Hamilton That Would Be Enough
The Beatles Hello Goodbye
Nick Drake ‘Cello Song
Yo La Tengo Tears Are In Your Eyes
Leif Vollebekk In the Midst of Blue and Green
John Legend All of Me
Sinéad O’Connor Last Day of Our Acquaintance
Khalid Talk
Nick Drake Way to Blue
Adele Someone Like You
Jackson Frank You Never Wanted Me
Bert Jansch Needle of Death
Aretha Franklin Respect
José González Heartbeats
Bon Iver Holocene
Tracy Chapman Fast Car
Vanessa Carlton A Thousand Miles
José González Down the Line
Hamilton Meet Me Inside
Simon and Garfunkel The Dangling Conversation
The Cure Friday I'm in Love
Sophie B. Hawkins Damn I Wish I Was Your Lover
Sade No Ordinary Love
Simply Red If You Don't Know Me By Now
Journey Don’t Stop Believing 
Toto Africa
Louis Armstrong What a Wonderful World
The Fray How to Save a Life
A-ha Take On Me
Zach Braff Guy Love
U2 With or Without You
Phil Collins Against All Odds
Tears for Fears Everybody Wants To Rule the World
Stevie Nicks & Lindsey Buckingham Landslide
Styx Show Me the Way
Yo La Tengo I Feel Like Going Home
Sufjan Stevens  For the Widows in Paradise, For the Fatherless in Ypsilanti
Tori Amos Silent All These Years
Aretha Franklin You Make Me Feel (natural woman)
John Coltrane But Not For Me
Dido Thank You
Vivaldi The 4 Seasons (Winter) I. Allegro Non Molto
Beastie Boys Freaky Hijiki
Beastie Boys The Gala Event
Elvis Presley Kentucky Rain
CJ Music Secret Tunnel
David Byrne I Know Sometimes A Man is Wrong / Don't Worry About the Government
"

"ben Rodrigues Was it real
Jonas brothers like its Christmas
Tyler the creator i am the grinch
Kendrick Lamar not like us
Frankie Valli can't take my eyes off of you
Otis Redding my girl
modern English i melt with you
the turtles happy together
Stephen Sanchez until I found you
alex Warren ordinary
the smashing pumpkins 1979
cage the elephant cigarette daydreams
green day good riddance 
girl in red we fell in love in october
the smiths there is a light that never goes 
the fitz and the tantrums out of my league
Redbone come and get your love
the la’s there she goes
Spin Doctors Two Princes
macklemore good old days
the bleachers lets get married
hercules go the distance
lifehouse yesterday's son
the script superheros
radical face the crooked kind
the Beatles I've just seen a face
the Beatles do you want to know a secret
the Beatles twist and shout
julie and the phantoms now or never
onerepublic secrets
onerepublic marching on
Michael franti say hey (I love you)
chuck berry run Rudolf run
chuck berry Johnny b Goode
lost and found dandelion love 
the next step yellow dress
the next step your smile
the next step tell the story
one direction story of my life
ABBA waterloo
macklemore glorious
mackelmore cant hold us
mackelmore maniac
imagine dragons west coast
imagine dragons waves
alec Benjamin must have been the wind
alec Benjamin older
alec Benjamin oh my god
alec Benjamin gotta be a reason
alec Benjamin the book of you and I"
"aespa	life's too short (english version)
nmixx	reality hurts 
ive	I am 
ween	transdermal celebration
nmixx 	high horse
kate bush	hounds of love
meovv	hands up
beck	up all night
byrne eno	regiment
soul coughing	down to this
talking heads	the great curve 
alice in chains	nutshell
fka twigs	striptease
kendrick lamar	swimming pool
meat puppets	backwater
brian wilson	heroes and villains
sly & the family stone	everyday people
DJ Shadow	mutual slump
Jethro Tull	we used to know
Mr. Bungle	carousel
Pink Floyd	Wot's... Uh the Deal
caroline polachek	bunny is a rider
diggable planets	pacifics
soundgarden	spoonman
pearl jam	given to fly
polyphia 	abc
caroline polachek	sunset
julian lage & Chris Eldridge	butter and eggs
r.e.m.	orange crush
nirvana	dumb
king gizzard	sense
tribe called quest	scenario
vampire weekend	unbelievers
jason isbell	if we were vampires
khruangbin	maria tambien
the police	so lonely
of montreal	oslo in the summertime
janelle monae	dance or die
gogol bordello	wanderlust King
mamamoo	gogobebe
sufjan stevens	casimir pulaski day
guns and roses	Don't Cry
of montreal	wraith pinned to the mist
Jason Isbell	Last of my kind
nine inch nails	the hand that feeds
tool 	crawl away
melvins	lizzy
nmixx	love is lonely
phish	heavy things
jimi hendrix	little wing"
"""

songs_raw_first = \
"""
"Arctic monkeys fluorescent adolescent 
Canned heat going up the country
Radio head fake plastic trees
Modest mouse king rat
Beach boys Kokomo 
The black and white years
Pain Excalibur 
Modest mouse parting of the sensory
Cake never there
Beck que onda guero 
Tv girl not allowed
Boston more than a feeling
Tame impala let it happen
Kanye west flashing lights
Tyler, the creator see you again
White stripes I’m bound to pack it up
Teddy bears punk rocker 
Nirvana the man who sold the world
Red hot chili peppers otherside
D4vd feel it
The strokes last nite
Dinosaur jr. feel the pain
Foxy Shazam oh lord
Laufey lover girl
Rainbow kitten surprise cocaine Jesus 
Buffalo Springfield for what it’s worth 
LCD sound system disco infiltrator
Speelburg when you want me
Vampire weekend diplomats son
Vampire weekend horchata
David Bowie star man
Queen under pressure 
Creed one last breath
Korn twist
Gorillaz rhinestone eyes
Radiohead let down
Radiohead paranoid android
Pixies caribou 
Pixies wave of mutilation
Modest mouse satin in a coffin
Tom petty, Jeff Lynne, Steve winwood, dhani Harrison, prince while my guitar gently weeps
The Beatles Helter skelter 
The Beatles day tripper
The Beatles I feel fine
Yeah yeah yeahs zero
Big thief simulation swarm
Indigo de Souza sleep talking
The police canary in a coal mine "
The flaming lips fight test
The mighty mighty boss tones to be impression that I get

1. The Rolling Stones She’s A Rainbow 
2. Wet Leg Pond Song 
3. Blues Traveler Hook
4. Rainbow Kitten Surprise Hide
5. Simon and Garfunkel Cecilia
6. Simon and Garfunkel America 
7. Simon and Garfunkel The only living boy in New York
8. Wet Leg mangetout
9. Fiona Apple Drumset 
10. Kitty Craft Alright 
11. Girlpool Static Somewhere 
12. The Beatles I Feel Fine 
13. Sour Widows I-90
14. Frog you know I’m down 
15. The Sundays summertime 
16. Alabama shakes sound and color 
17. Jack Johnson Upside down 
18. Barenaked ladies baby seat 
19. Big thief time escaping 
20. Big thief Humans
21. Big thief animals 
22. Big thief simulation swarm 
23. Mother mother legs away 
24. Modest house all night diner 
25. Yeah yeah yeahs maps
26. Wallows trust fall 
27. Modest mouse never ending math equation 
28. Vampire weekend step 
29. ABBA should I laugh or cry 
30. Sixpence none the richer kiss me 
31. Faye Webster Jonny 
32. The strokes is this it 
33. The flaming lips fight test
34. The smashing pumpkins Cupid de Locke 
35. Fog lake painfully 
36. Lorde 400 lux 
37. Lorde love club 
38. Jack Johnson My mind is for sale 
39. Eels novacaine for the soul 
40. Eels my beloved monster 
41. Geese taxes 
42. No doubt underneath it all
43. No doubt Sunday morning 
44. Tia Blake plastic Jesus 
45. Wilco heavy metal drummer 
46. Modest mouse ocean breathes salty 
47. Odie Leigh already on my mind 
48. Wilco I’m the man who loves you 
49. She and him why do you let me stay here
50. Wilco love is everywhere (beware)
"
"
Pain futz said julie
Cage the Elephant Cigarette Daydreams 
The Backseat Lovers Kilby Girl
Cat Stevens Father and Son
Wilco Heavy Metal Drummer
Julia Jacklin Someday
Miley Cyrus Flowers
Rabbit! Hello & Goodbye
Taylor Swift You need to Calm Down
Lizzo Good as Hell
The Neighbourhood Sweater Weather
Fleet Foxes Mykonos
Weird Al Foil
Cosmo Sheldrake Come Along
Gary Jules Mad World
East Mountain High School Recording Arts Starfruit House
Jonas Brothers Waffle House
Moxy Fruvous King of Spain
Wheatus Teenage Dirtbag
Lizzo Pink
Dua Lipa Levitating
Ed Sheeran Shape of You
The Monkees Riu Chui
Mike Phirman Cat Cat Frog Frog
Mo Phillips Cloud Skateboard
Bad lip reading Seagulls! (Stop it now)
Blind Melon Three is a magic number
Maroon 5 What Lovers do
Peach pit Did I make you cry on Christmas Day?
Hole Celebrity Skin
7 Year Bitch The Scratch
C & C Music Factory Gonna Make You Sweat
The Shins Phantom Limb
Ryan Miller Tiny tree Christmas
Glass Animals heat waves
Modest Mouse missed the boat
OK Go white knuckles
Peter Bjorn and John young folks
Vampire Weekend step
Imagine Dragons sharks
Ben Folds five kate
Milky Chance synchronize
Simon and Garfunkel the boxer
Mary travers rhymes and reasons
Weezer undone the sweater song
Depeche Mode everything counts
They Might be Giants why does the sun shine 
Liz Phair supernova 
The Decemberists rox in the box
ABBA lay all your love on me
"
"Good Old War Tell Me What You Want From Me
Rolling Stones Waiting on a Friend
Common The Light
Hamilton That Would Be Enough
The Beatles Hello Goodbye
Nick Drake ‘Cello Song
Yo La Tengo Tears Are In Your Eyes
Leif Vollebekk In the Midst of Blue and Green
John Legend All of Me
Sinéad O’Connor Last Day of Our Acquaintance
Khalid Talk
Nick Drake Way to Blue
Adele Someone Like You
Jackson Frank You Never Wanted Me
Bert Jansch Needle of Death
Aretha Franklin Respect
José González Heartbeats
Bon Iver Holocene
Tracy Chapman Fast Car
Vanessa Carlton A Thousand Miles
José González Down the Line
Hamilton Meet Me Inside
Simon and Garfunkel The Dangling Conversation
The Cure Friday I'm in Love
Sophie B. Hawkins Damn I Wish I Was Your Lover
Sade No Ordinary Love
Simply Red If You Don't Know Me By Now
Journey Don’t Stop Believing 
Toto Africa
Louis Armstrong What a Wonderful World
The Fray How to Save a Life
A-ha Take On Me
Zach Braff Guy Love
U2 With or Without You
Phil Collins Against All Odds
Tears for Fears Everybody Wants To Rule the World
Stevie Nicks & Lindsey Buckingham Landslide
Styx Show Me the Way
Yo La Tengo I Feel Like Going Home
Sufjan Stevens  For the Widows in Paradise, For the Fatherless in Ypsilanti
Tori Amos Silent All These Years
Aretha Franklin You Make Me Feel (natural woman)
John Coltrane But Not For Me
Dido Thank You
Vivaldi The 4 Seasons (Winter) I. Allegro Non Molto
Beastie Boys Freaky Hijiki
Beastie Boys The Gala Event
Elvis Presley Kentucky Rain
CJ Music Secret Tunnel
David Byrne I Know Sometimes A Man is Wrong / Don't Worry About the Government
"

"ben Rodrigues Was it real
Jonas brothers like its Christmas
Tyler the creator i am the grinch
Kendrick Lamar not like us
Frankie Valli can't take my eyes off of you
Otis Redding my girl
modern English i melt with you
the turtles happy together
Stephen Sanchez until I found you
alex Warren ordinary
the smashing pumpkins 1979
cage the elephant cigarette daydreams
green day good riddance 
girl in red we fell in love in october
the smiths there is a light that never goes 
the fitz and the tantrums out of my league
Redbone come and get your love
the la’s there she goes
Spin Doctors Two Princes
macklemore good old days
the bleachers lets get married
hercules go the distance
lifehouse yesterday's son
the script superheros
radical face the crooked kind
the Beatles I've just seen a face
the Beatles do you want to know a secret
the Beatles twist and shout
julie and the phantoms now or never
onerepublic secrets
onerepublic marching on
Michael franti say hey (I love you)
chuck berry run Rudolf run
chuck berry Johnny b Goode
lost and found dandelion love 
the next step yellow dress
the next step your smile
the next step tell the story
one direction story of my life
ABBA waterloo
macklemore glorious
mackelmore cant hold us
mackelmore maniac
imagine dragons west coast
imagine dragons waves
alec Benjamin must have been the wind
alec Benjamin older
alec Benjamin oh my god
alec Benjamin gotta be a reason
alec Benjamin the book of you and I"
"aespa	life's too short (english version)
nmixx	reality hurts 
ive	I am 
ween	transdermal celebration
nmixx 	high horse
kate bush	hounds of love
meovv	hands up
beck	up all night
byrne eno	regiment
soul coughing	down to this
talking heads	the great curve 
alice in chains	nutshell
fka twigs	striptease
kendrick lamar	swimming pool
meat puppets	backwater
brian wilson	heroes and villains
sly & the family stone	everyday people
DJ Shadow	mutual slump
Jethro Tull	we used to know
Mr. Bungle	carousel
Pink Floyd	Wot's... Uh the Deal
caroline polachek	bunny is a rider
diggable planets	pacifics
soundgarden	spoonman
pearl jam	given to fly
polyphia 	abc
caroline polachek	sunset
julian lage & Chris Eldridge	butter and eggs
r.e.m.	orange crush
nirvana	dumb
king gizzard	sense
tribe called quest	scenario
vampire weekend	unbelievers
jason isbell	if we were vampires
khruangbin	maria tambien
the police	so lonely
of montreal	oslo in the summertime
janelle monae	dance or die
gogol bordello	wanderlust King
mamamoo	gogobebe
sufjan stevens	casimir pulaski day
guns and roses	Don't Cry
of montreal	wraith pinned to the mist
Jason Isbell	Last of my kind
nine inch nails	the hand that feeds
tool 	crawl away
melvins	lizzy
nmixx	love is lonely
phish	heavy things
jimi hendrix	little wing"
"""



def main():
    # remove quotes from song list
    songs_clean = songs_raw.replace('"', '')

    #remove numbering from song list
    import re
    songs_clean = re.sub(r'^\s*\d+\.\s*', '', songs_clean, flags=re.MULTILINE)

    #titles = [line.strip() for line in (songs_clean).splitlines()
    #            if line.strip()]
    titles = [
        re.sub(r'\s+', ' ', line).strip()
        for line in songs_clean.splitlines()
        if line.strip()
    ]
    # randomize the order of titles
    import random
    random.shuffle(titles)

    for title in titles:
        print(title)


# main
if __name__ == "__main__":
    main()

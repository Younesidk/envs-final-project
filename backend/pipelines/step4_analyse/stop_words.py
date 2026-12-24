"""Lists of very common words ("the", "le", "que"...) that say nothing about a subject.

Pipeline: step 4, *analyser les informations*. This file contains data only.
`words.py` uses it so that a word such as "avec" is never announced as a trend.

The lists are short on purpose: a longer list risks hiding a real subject. If a
useless word appears in the rising terms, there are two ways to remove it: add
it here, or reject its alert in the app (step 6 then ignores it).

Words of one or two letters are missing because `words.py` already skips them.
Apostrophes cut words in two, so "don't" is listed as "don" and "qu'il" as "il".
"""

ENGLISH = """
about above actually after again against all almost already also although always
and another any anyone anything are aren around away back because been before
being best better between both but came can cannot come comes coming could couldn
did didn does doesn doing don done down during each either else enough even ever
every everyone everything few find first for from get gets getting give goes
going gonna good got great had hadn has hasn have haven having her here hers him
his how however into isn its itself just keep know last least less let like
literally little long look looking looks lot made make makes making many may
maybe mean might more most much must myself need needs never new next not nothing
now off often one ones only other others our out over own part people perhaps
please pretty put quite rather really right said same saw say saying says see
seen she should shouldn since some someone something still stuff such sure take
taking tell than thank thanks that the their them then there these they thing
things think this those though thought through today together told tomorrow too
took trying two under until use used uses using very via want wants was wasn way
well went were weren what when where whether which while who whole whom whose why
will with within without won work would wouldn yes yesterday yet you your yours
yourself year years day days week weeks time times
"""

FRENCH = """
afin ailleurs ainsi ait alors après assez aucun aucune aujourd auquel aura
aurait aussi autant autre autres aux avaient avais avait avant avec avez avoir
avons ayant beaucoup bien bon bonjour bonne car ceci cela celle celles celui
cependant certain certaines certains ces cet cette ceux chaque chez chose choses
comme comment contre dans dehors déjà demain depuis des dernier dernière deux
devant devrait dire dit doit donc dont encore enfin ensuite entre est était
étaient étais étant état été être eux fait faire fais fait faites falloir faut
fois font hier hors hui ici ils jamais jour jours jusqu juste leur leurs lors
lorsque lui mais mal malgré même mêmes merci mes mettre mieux moi moins mois mon
monde ne nos notre nous nouveau nouveaux nouvel nouvelle nouvelles ont ou où par
parce parfois parmi pas pendant personne petit petite peu peut peuvent peux
plus plusieurs plutôt pour pourquoi pourrait pouvoir près presque puis puisque
quand que quel quelle quelles quelque quelques quels qui quoi rien sans sauf
savoir selon sera serait ses seul seule seulement sinon soi soient sois soit
sommes son sont sous souvent suis sur surtout tandis tant tel telle tellement
tels temps tes toi ton toujours tous tout toute toutes très trop trouve une vais
vas vers veut veux via voici voilà voir voit vont vos votre vous vraiment vrai
année années ans
"""

SPANISH = """
ahora algo alguien alguna algunas alguno algunos ante antes aquí así aunque bien
cada casi como con contra cosa cosas cual cuando cuanto dar debe del desde
después día días dice donde dos durante ella ellas ellos entonces entre era eran
eres esa esas ese eso esos esta está estaba estamos están estar estas este esto
estos estoy fue fueron gracias había hacer hace hacen hacia han has hasta hay
hola hoy incluso las les los luego más mejor menos mientras mis mismo mucha
muchas mucho muchos muy nada nadie ninguna ninguno nos nosotros nuestra nuestro
nunca otra otras otro otros para parece pero poco poder por porque pues puede
pueden puedo que qué quién quien quiere sea según ser será si sí sido siempre
sin sobre solo sólo somos son soy sus también tan tanto tener tengo tiene tienen
toda todas todavía todo todos tras tus una unas uno unos usted vez ver voy
"""

PORTUGUESE = """
agora ainda alguém algum alguma algumas alguns antes aos apenas aqui aquela
aquele aquilo assim até bem cada com como contra das dela dele deles depois desde
dessa desse desta deste dia dias disso disto dizer dois dos ela elas ele eles
enquanto então entre era eram essa essas esse esses esta está estão estar estas
este estes estou eu faz fazer fazendo foi foram gente hoje isso isto já lá mais
mas meio melhor menos mesmo meu meus minha muita muitas muito muitos nada não nas
nem nos nossa nosso nunca onde ontem outra outras outro outros para pela pelo
pelas pelos pode podem por porque pouco pra pro qual qualquer quando quanto quase
que quem quer são seja sem sempre ser será seu seus sim sobre sou sua suas também
tanto tão tem têm tenho ter teu toda todas todo todos tudo uma umas uns vai vão
vez você vocês vou
"""

GERMAN = """
aber alle allem allen aller alles als also andere anderen auch auf aus bei beim
bereits bin bis bist damit dann das dass dein dem den denn der des deshalb dich
die dies diese diesem diesen dieser dieses dir doch dort durch ein eine einem
einen einer eines einfach einmal etwas euch euer für ganz gar gegen geht gibt gut
habe haben hat hatte hätte heute hier hin ihm ihn ihnen ihr ihre ihren ihrer
immer ist jede jeden jeder jedes jetzt kann kannst kein keine keinen können
könnte machen macht mal man mehr mein meine mich mir mit muss müssen nach nicht
nichts noch nun nur oder ohne schon sehr sein seine seinen seit selbst sich sie
sind sogar soll sollte sondern sowie über und uns unser unter viel viele vom von
vor wäre war waren warum was weil weiter welche wenn wer werden wie wieder will
wir wird wirklich wird wo wohl wurde wurden würde zu zum zur zwar zwischen
"""

DUTCH = """
aan alle alleen als altijd andere ben bent bij dan dat deze die dit doen doet
door dus een eens eerst eigenlijk elke en enkel er even gaan gaat geen geweest
gewoon goed haar had hebben hebt heeft heel hem het hier hij hoe hun iemand iets
ik in is je jij jou jouw jullie kan kunnen maar maken me meer men met mij mijn
moet moeten naar niet niets nog nooit nou nu of om omdat ons ook op over te tegen
toch toen tot uit van vandaag veel voor waar waarom want waren was wat we weer
wel welke werd wie wij wil willen worden wordt zal ze zeer zelf zich zij zijn zo
zonder zou zouden
"""

ITALIAN = """
abbiamo adesso alcuni alla alle allo allora altra altre altri altro anche ancora
anni appena avere bene che chi ciò come con così cosa cose cui dal dalla dalle
degli dei del della delle dello dentro devo dire dopo dove due era erano essere
fare fatto fino forse gli grazie hai hanno invece lei loro lui mai meglio meno
mentre mia mio molta molte molti molto nei nel nella nelle nessuno niente noi non
nostra nostro nulla ogni oggi oltre per perché però più poco poi prima proprio
può qualche qualcosa quale quando quanto quasi quella quelle quelli quello questa
queste questi questo qui quindi sarà sempre senza sei sia siamo solo sono sopra
sta stata stato stesso sua sue sugli sui sul sulla suo suoi tanto troppo tua tuo
tutta tutte tutti tutto una uno verso voi volta vuole
"""

# Pieces of web addresses and habits of social networks. They are not a language,
# but they are just as empty of meaning.
INTERNET = """
amp com html http https lol org repost retweet via www
"""


def _join_lists(*lists: str) -> frozenset[str]:
    """Turn the texts above into one set of words, quick to search."""
    return frozenset(" ".join(lists).split())


STOP_WORDS = _join_lists(ENGLISH, FRENCH, SPANISH, PORTUGUESE, GERMAN, DUTCH, ITALIAN, INTERNET)

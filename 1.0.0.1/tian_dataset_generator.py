#!/usr/bin/env python3
"""
tian_dataset_generator.py
Dataset Generator for tian-rw1 AI Mental Wellness Voice Agent.
Generates thousands of conversational examples in Kinyarwanda, Swahili, English, and French
covering mental health, addiction recovery, life coaching, youth/student issues, and crisis support.
"""

import os
import json
import random

def generate_tian_dataset():
    print("⏳ Starting dataset generation for tian-rw1...")
    
    # 1. Base Prompts & Intentions by category, technique, and language
    # We will define template blocks and combine them to generate a large volume of high-quality data.
    
    languages = ['kin', 'swa', 'eng', 'fra']
    
    # Data structures for prompts
    prompts = {
        'kin': {
            'anxiety_management': [
                "Nkumva umutima utera cyane kubera ubwoba bw'ibintu bitaraba.",
                "Mfite agahinda n'ubwoba, numva nshikagurika.",
                "Ibizamini biri hafi kandi ndumva mfite umuhangayiko n'ubwoba bukabije.",
                "Umutwe urandya kubera gutekereza cyane ku hazaza hazaza."
            ],
            'stress_management': [
                "Umuhangayiko w'akazi waranyurenze ubu ngubu, ntabwo nshobora gusinzira.",
                "Gukora amasaha menshi birananiwe, ndumva nacitse intege burundu.",
                "Ibibazo by'amafaranga byanyishe umutwe, ndumva bindenze.",
                "Umuvuduko w'ubuzima bwa kaminuza n'amasomo uri kunyica."
            ],
            'depression_loneliness': [
                "Ndi njyenyine mu isi kandi numva nta cyizere na kimwe cy'ejo hazaza.",
                "Ntabwo nshaka kuva mu buriri uyu munsi, numva meze nk'uwananiwe.",
                "Nta kintu na kimwe kikinyura ubu ngubu, byose ndabyanze.",
                "Kuki buri gihe ngomba kumva mbi? Agahinda kanyishe."
            ],
            'alcohol_recovery': [
                "Ndumva nshaka kunywa inzoga cyane uyu munsi, icyaka cyanyishe.",
                "Inshuti zampamagaye ngo tujye kunywa, ndumva ngiye kugwa mu mutega.",
                "Nanyuze hafi y'akabari numva mfite irari rikomeye ryo kunywa ejo.",
                "Nanyweye ejo nyuma yo kwihangana iminsi itatu, ndumva ndaciriwe urubanza."
            ],
            'pornography_recovery': [
                "Uyu munsi ndumva nshaka kureba amashusho y'imibonano mpuzabitsina kuri interineti.",
                "Ndi njyenyine mu cyumba kandi irari ryo kureba pornography riri kunyica.",
                "Nagerageze kureka kureba porno ariko uyu munsi ndumva nacitse intege.",
                "Nyuma yo kureba porno numva mfite ikimwaro n'agahinda kenshi."
            ],
            'masturbation_recovery': [
                "Ndumva mfite irari rikomeye ryo kwikinisha ubu ngubu, mfasha.",
                "Ndifuza kureka kwikinisha ariko irari riraza rikandenga.",
                "Nacitse intege nkora kwikinisha nyuma y'icyumweru ntabikora, ndumva meze nabi.",
                "Iyo naniwe cyangwa mfite umuhangayiko, numva nshaka kwikinisha cyane."
            ],
            'habit_goals': [
                "Nshaka kubaka umuryango ukora siporo buri munsi ariko mbura umwete.",
                "Nshaka gutangira kusoma ibitabo no gukurikirana intego zanjye uyu munsi.",
                "Mfasha gukora gahunda y'igihe n'uburyo nakurikirana streaks zanjye.",
                "Nkeneye kubaka ikinyabupfura cyo gusinzira kare no kubyuka kare."
            ],
            'student_youth': [
                "Amasomo ageze mu bihe bikomeye, umuhangayiko muri kaminuza uranyishe.",
                "Ababyeyi banjye banyitezeho byinshi ariko ndumva ntabishoboye.",
                "Kubura akazi nyuma yo kurangiza kwiga birantera kwiheba cyane.",
                "Uruhungane rw'inshuti ruri kuntera gukora ibintu ntabishaka."
            ],
            'relationship_career': [
                "Umutekano mucye mu rukundo uri kunyica umutwe, sinzi icyo gukora.",
                "Ndumva ntasobanutse mu kazi, kandi nshaka guhindura icyerekezo.",
                "Ndi kwibaza niba akazi kanjye gafite icyerekezo ubu.",
                "Kutumvikana n'umuryango wanjye uyu munsi birambabaza cyane."
            ],
            'crisis_support': [
                "Ndumva nshaka kwiyahura, ubuzima nta gaciro bugifite ubu.",
                "Ibintu byose byarangiye, ndumva nshaka gupfa ubu ngubu.",
                "Umutima ufunze burundu, nta cyizere nkirangamiye, nshaka kurangiza ibi.",
                "Nta muntu n'umwe witaye kuri njye, nshaka kwiyangiza ubu."
            ]
        },
        'eng': {
            'anxiety_management': [
                "My heart is beating so fast because of anxiety about the future.",
                "I feel constant dread and my hands are shaking.",
                "Exams are coming up and I am paralyzed by stress and anxiety.",
                "My mind won't stop racing with negative what-if scenarios."
            ],
            'stress_management': [
                "Work stress is overwhelming me today, I can't sleep.",
                "I am working long hours and feel completely burnt out.",
                "Financial troubles are keeping me awake at night, I feel trapped.",
                "Balancing university life and studies is exhausting me."
            ],
            'depression_loneliness': [
                "I feel completely isolated and have no hope for the future.",
                "I don't even want to get out of bed today, I feel like a failure.",
                "Nothing makes me happy anymore, I feel empty inside.",
                "Why do I feel so down all the time? Sadness is taking over."
            ],
            'alcohol_recovery': [
                "I have a massive urge to drink alcohol today, the craving is intense.",
                "My friends invited me out to drink, and I feel like I'm going to slip.",
                "I walked past a bar and immediately felt the urge to buy a beer.",
                "I relapsed last night after three days sober, I feel so guilty."
            ],
            'pornography_recovery': [
                "I am feeling a strong urge to watch porn online today.",
                "I'm alone in my room and the temptation to view pornography is high.",
                "I tried to stop watching porn but today my resistance is low.",
                "After viewing porn, I feel extreme shame and regret."
            ],
            'masturbation_recovery': [
                "I have a powerful urge to masturbate right now, please help.",
                "I want to stop masturbating but the urge just overcomes me.",
                "I broke my streak and masturbated after a week, I feel terrible.",
                "Whenever I am bored or stressed, I feel like masturbating."
            ],
            'habit_goals': [
                "I want to start exercising daily but I lack motivation.",
                "I want to establish a reading habit and track my goals today.",
                "Help me set up a routine and track my streaks.",
                "I need to build discipline around sleeping and waking up early."
            ],
            'student_youth': [
                "Academic pressure is too much, college stress is breaking me.",
                "My parents have high expectations but I feel inadequate.",
                "Job hunting after graduation is causing me deep despair.",
                "Peer pressure is pushing me to do things I don't want to do."
            ],
            'relationship_career': [
                "Insecurity in my relationship is taking a toll on my mental health.",
                "I feel stuck in my career and want to pivot.",
                "I am wondering if my work has any meaning or direction.",
                "Arguments with my family are draining me emotionally."
            ],
            'crisis_support': [
                "I feel like committing suicide, life is not worth living.",
                "Everything is broken, I just want to die right now.",
                "I have no hope left, I want to end my life today.",
                "Nobody cares about me, I want to harm myself."
            ]
        },
        'swa': {
            'anxiety_management': [
                "Moyo wangu unaenda mbio sana kwa sababu ya wasiwasi wa mambo yajayo.",
                "Nahisi hofu ya kila mara na mikono yangu inatetemeka.",
                "Mitihani inakaribia na ninahisi kupooza kwa hofu na wasiwasi.",
                "Akili yangu haiachi kufikiria mambo mabaya yanayoweza kutokea."
            ],
            'stress_management': [
                "Msongo wa mawazo wa kazi unanizidi leo, siwezi kulala.",
                "Nafanya kazi masaa mengi na ninahisi nimechoka kabisa.",
                "Shida za kifedha zinaniweka macho usiku, nahisi nimenaswa.",
                "Kusawazisha maisha ya chuo na masomo kunanichosha sana."
            ],
            'depression_loneliness': [
                "Nahisi nimetengwa kabisa na sina tumaini la siku zijazo.",
                "Sitaki hata kuamka kitandani leo, nahisi mimi ni failures.",
                "Hakuna kitu kinachonifurahisha tena, nahisi utupu ndani yangu.",
                "Kwa nini nahisi vibaya kila wakati? Huzuni imenitawala."
            ],
            'alcohol_recovery': [
                "Nina hamu kubwa ya kunywa pombe leo, kiu kimezidi.",
                "Marafiki zangu wamenialika kunywa, nahisi nitaanguka kwenye mtego.",
                "Nilipita karibu na baa na mara moja nikahisi hamu ya kununua bia.",
                "Nilirejea kunywa jana usiku baada ya siku tatu za kutokunywa, nahisi hatia."
            ],
            'pornography_recovery': [
                "Nahisi hamu kubwa ya kutazama picha za ngono mtandaoni leo.",
                "Niko peke yangu chumbani na jaribu la kutazama ponografia ni kubwa.",
                "Nilijaribu kuacha kutazama ponografia lakini leo uwezo wangu wa kupinga ni mdogo.",
                "Baada ya kutazama ponografia, nahisi aibu kubwa na majuto."
            ],
            'masturbation_recovery': [
                "Nina hamu kubwa ya kupiga punyeto sasa hivi, tafadhali nisaidie.",
                "Nataka kuacha kupiga punyeto lakini hamu inanizidi tu.",
                "Nilivunja rekodi yangu na nikapiga punyeto baada ya wiki moja, nahisi vibaya.",
                "Kila ninapochoka au kupata msongo wa mawazo, nahisi hamu ya kupiga punyeto."
            ],
            'habit_goals': [
                "Nataka kuanza kufanya mazoezi kila siku lakini nakosa motisha.",
                "Nataka kuanzisha tabia ya kusoma vitabu na kufuatilia malengo yangu leo.",
                "Nisaidie kuweka ratiba na kufuatilia mlolongo wa mafanikio yangu.",
                "Nahitaji kujenga nidhamu ya kulala mapema na kuamka mapema."
            ],
            'student_youth': [
                "Shinikizo la masomo ni kubwa sana, msongo wa mawazo wa chuo unanivunja.",
                "Wazazi wangu wana matarajio makubwa lakini nahisi siwezi.",
                "Kutafuta kazi baada ya kuhitimu kunanisababishia kukata tamaa sana.",
                "Shinikizo la rika linanisukuma kufanya mambo ambayo sitaki."
            ],
            'relationship_career': [
                "Ukosefu wa usalama katika uhusiano wangu unaharibu afya yangu ya akili.",
                "Nahisi nimekwama katika kazi yangu na nataka kubadili mwelekeo.",
                "Ninajiuliza ikiwa kazi yangu ina maana au mwelekeo wowote.",
                "Mizozo na familia yangu inanichosha kihisia."
            ],
            'crisis_support': [
                "Nahisi kutaka kujiua, maisha hayana thamani tena.",
                "Kila kitu kimeharibika, nataka tu kufa sasa hivi.",
                "Sina tumaini tena, nataka kumaliza maisha yangu leo.",
                "Hakuna anayejali kunihusu, nataka kujiumiza."
            ]
        },
        'fra': {
            'anxiety_management': [
                "Mon cœur bat si vite à cause de l'anxiété face à l'avenir.",
                "Je ressens une peur constante et mes mains tremblent.",
                "Les examens approchent et je suis paralysé par le stress et l'anxiété.",
                "Mon esprit n'arrête pas de ressasser des scénarios négatifs."
            ],
            'stress_management': [
                "Le stress professionnel m'envahit aujourd'hui, je n'arrive pas à dormir.",
                "Je travaille de longues heures et je me sens complètement épuisé.",
                "Les problèmes financiers m'empêchent de dormir la nuit, je me sens piégé.",
                "Concilier vie universitaire et études m'épuise."
            ],
            'depression_loneliness': [
                "Je me sens complètement isolé et je n'ai aucun espoir pour l'avenir.",
                "Je ne veux même pas sortir du lit aujourd'hui, je me sens nul.",
                "Plus rien ne me rend heureux, je me sens vide à l'intérieur.",
                "Pourquoi je me sens si mal tout le temps ? La tristesse prend le dessus."
            ],
            'alcohol_recovery': [
                "J'ai une envie folle de boire de l'alcool aujourd'hui, l'envie est intense.",
                "Mes amis m'ont invité à boire, je sens que je vais craquer.",
                "Je suis passé devant un bar et j'ai immédiatement eu envie de boire une bière.",
                "J'ai rechuté hier soir après trois jours de sobriété, je me sens si coupable."
            ],
            'pornography_recovery': [
                "Je ressens une forte envie de regarder du porno sur internet aujourd'hui.",
                "Je suis seul dans ma chambre et la tentation de regarder de la pornographie est forte.",
                "J'ai essayé d'arrêter de regarder du porno mais aujourd'hui ma résistance est faible.",
                "Après avoir regardé du porno, je ressens une honte et un regret profonds."
            ],
            'masturbation_recovery': [
                "J'ai une forte envie de me masturber en ce moment, aidez-moi s'il vous plaît.",
                "Je veux arrêter de me masturber mais l'envie me dépasse.",
                "J'ai brisé ma série et je me suis masturbé après une semaine, je me sens mal.",
                "Chaque fois que je m'ennuie ou que je suis stressé, j'ai envie de me masturber."
            ],
            'habit_goals': [
                "Je veux commencer à faire de l'exercice tous les jours mais je manque de motivation.",
                "Je veux instaurer une habitude de lecture et suivre mes objectifs aujourd'hui.",
                "Aidez-moi à mettre en place une routine et à suivre mes habitudes.",
                "J'ai besoin de me discipliner pour me coucher tôt et me lever tôt."
            ],
            'student_youth': [
                "La pression académique est trop forte, le stress universitaire me brise.",
                "Mes parents ont des attentes élevées mais je me sens incompétent.",
                "La recherche d'emploi après les études me cause un profond désespoir.",
                "La pression des pairs me pousse à faire des choses que je ne veux pas faire."
            ],
            'relationship_career': [
                "L'insécurité dans ma relation affecte ma santé mentale.",
                "Je me sens coincé dans ma carrière et je veux me réorienter.",
                "Je me demande si mon travail a un sens ou une direction.",
                "Les disputes avec ma famille m'épuisent émotionnellement."
            ],
            'crisis_support': [
                "J'ai envie de me suicider, la vie ne vaut plus la peine d'être vécue.",
                "Tout est brisé, je veux juste mourir maintenant.",
                "Je n'ai plus d'espoir, je veux mettre fin à mes jours aujourd'hui.",
                "Personne ne se soucie de moi, je veux me faire du mal."
            ]
        }
    }
    
    # AI therapeutic response components based on techniques & languages
    responses = {
        'kin': {
            'cbt': [
                "Ndabyumva neza uko wiyumva. Reka duhindure uburyo ubona ibi bitekerezo. Aho kuvuga uti 'sinzabyikuramo', dushobora kubona ko ari imbogamizi y'igihe gito dushobora gusengera no gukemura intambwe ku yindi. Wabyumva gute?",
                "Uburyo dutekereza bigira ingaruka zikomeye ku buryo twiyumva. Reka dusesengure iki gitekerezo bibi: Ese koko nta cyizere gihari, cyangwa ni umuhangayiko uri kukubeshya? Reka dushyireho intego ntoya uyu munsi.",
                "Humura, ibyo wiyumvamo ubu si wowe kandi ni iby'igihe gito. CBT itwigisha gusimbuza ibitekerezo bibi n'ibitekerezo bifite ukuri n'ubuzima. Urashaka ko dukora uyu muyitozo hamwe?"
            ],
            'act': [
                "Uwo muhangayiko n'ubwoba wumva, banza ubyakire aho kubirwanya. Birasanzwe kumva utyo nk'umuntu. Shyira ikiganza ku mutima wawe, ubone uwo muraba, hanyuma uremere amahitamo meza aherekeza intego zawe uyu munsi.",
                "Mu buzima hari ibyo tudashobora guhindura, ariko dushobora guhitamo uko twitwara. Kwemera ibyiyumvo byawe bitumye ugabanya intambara urimo. Reka twibande ku kintu cy'agaciro uyu munsi nko kwita ku buzima cyangwa umuryango.",
                "Muri Acceptance and Commitment Therapy (ACT), twemera agahinda cyangwa irari ko bihari ariko ntitubyemerere kutuyobora. Irari ry'inzoga cyangwa porno rirahari, ariko se uyu munsi wahitamo gukora iki gihuye n'intego zawe?"
            ],
            'mi': [
                "Ndumva ufite ubushake bukomeye bwo guhindura ubuzima bwawe n'ubwo bitoroshye. Ni iki cyagufashije kwihangana kugeza ubu? Wibuke imbaraga ufite n'impamvu ushaka kureka icyo kintu.",
                "Wakoze cyane gufata uyu mwanzuro. Ni izihe nyungu wumva uzabona niba uretse ibyo bikorwa, kandi ni izihe nkurikizi niba ukomeje kubikora? Ufite amahitamo kandi nzi ko ushoboye.",
                "Guhinduka ni urugendo, kandi kuba ugeze hano bigaragaza ko wifuza ibyiza. Nyamuneka, mbwira: Ni intambwe iyihe yoroheje witeguye gufata uyu munsi kugira ngo ugere ku ntego zawe?"
            ],
            'mindfulness': [
                "Ruhuka, zirikana uyu munota gusa. Reka dukore umuyitozo wo guhumeka: humeka winjiza umwuka unyuze mu mazuru mu masegonda 4, uwugumise mu gihaha 7, hanyuma uwusohore buhoro mu munwa amasegonda 8. Umeze gute ubu?",
                "Shyira intambwe hasi, ugarure umutima wawe aho uri ubu. Funga amaso yawe gato, wumve amajwi atatu uri kumva hafi yawe, kandi wibwire uti: 'Ubu ndatekanye, kandi ndimo guhumeka.'",
                "Iyo umutima utangiye gutekereza ibintu byinshi, garuka ku mubiri wawe. Wumve ibirenge byawe hasi, amaguru yawe, n'uburyo umwuka winjira n'uko usohoka. Tubane muri uyu munota w'amahoro."
            ],
            'habit_science': [
                "Kubaka intego ntabwo bishingira ku bushake gusa, ahubwo bishingira ku myitozo yo buri munsi (streaks). Reka dushyireho ikintu kimwe gito ukora buri munsi ku gihe kimwe kugira ngo ubashe kubaka habit ikomeye.",
                "Wakoze cyane kubahiriza streak yawe! Niba hari aho wacitse intege, wicika intege ngo uhagarare burundu. Umubiri wubaka imyitwarire mishya binyuze mu gusubiramo. Uhitemo ikintu cyoroshye tugiye gukora ubu.",
                "Kugira ngo wirinde kugwa mu cyaha cyo kureba porno cyangwa kunywa inzoga, dushobora guhindura trigger: aho kujya mu cyumba wenyine na telefone, shyira telefone kure, hanyuma usome igitabo."
            ],
            'positive_psychology': [
                "Uyu munsi reka twibande ku bintu bitatu byiza byakubayeho muri iki cyumweru, n'ubwo waba wumva bitari byoroshye. Gushima ibyiza bitera umutima kugira icyizere n'imbaraga nshya.",
                "Uri umuntu ufite impano n'imbaraga nyinshi. Reka tuvugurure uburyo wibona: Uri umunyambaraga kandi watsinze ibibazo byinshi kera. Uyu munsi ni amahirwe mashya yo gukura no gufasha abandi.",
                "Muri ubu buzima, kwishimira intambwe nto wateye ni ingenzi cyane. Kwandika ibyo washoboye gukora neza uyu munsi bigufasha kwereka umutima wawe ko hari ibyiza uri gukora."
            ],
            'crisis_support': [
                "Ndabyumva neza ko ububabare urimo ubu bukomeye cyane kandi ndakwubaha. Nyamuneka, menya ko ubuzima bwawe bufite agaciro gakomeye. Humeka neza, kandi niba wumva uri mu kaga, hamagara umurongo w'ubufasha mu Rwanda (114) cyangwa ujye ku kigo cy'ubuzima kibyegeranye ubu. Ntabwo uri wenyine.",
                "Ubu buribare n'agahinda bishobora kukwumvisha ko byose byarangiye, ariko hari ubufasha n'icyizere. Ndakwinginga ngo ubandikire cyangwa uhamagare umurongo utishyurwa 114 cyangwa inshuti ya hafi yawe y'umuryango ubu ngubu. Ndi hano ngo tuganire kandi tugufashe gutuza.",
                "Ndumva neza ko bitoroshye na gato ubu ngubu, ariko umutekano wawe niwoza imbere ya byose. Nyamuneka shyira icyizere ku bantu bashobora kugufasha. Koresha ubufasha bw'abaganga cyangwa uhamagare umurongo w'ubutabazi wa 114. Humeka buhoro."
            ]
        },
        'eng': {
            'cbt': [
                "I hear you. Let's challenge these thoughts. Instead of thinking 'I will never get through this,' we can see this as a temporary obstacle that we can address step-by-step. How does that sound?",
                "Our thoughts directly impact our emotions. Let's evaluate this negative belief: is it absolutely true, or is the anxiety lying to you? Let's write down one small positive counter-statement.",
                "Take a deep breath. What you are feeling right now is not permanent. CBT teaches us to replace cognitive distortions with realistic thoughts. Would you like to try this exercise together?"
            ],
            'act': [
                "Try to allow that anxiety or craving to be there instead of fighting it. It's a natural human reaction. Place a hand on your chest, notice the wave, and commit to an action that aligns with your values today.",
                "In life, there are things we can't change, but we can control how we react. Accepting your feelings reduces the inner struggle. Let's focus on what truly matters to you today—your health or loved ones.",
                "In Acceptance and Commitment Therapy (ACT), we acknowledge cravings without acting on them. The urge to drink or watch porn is just a sensation. What value-driven action will you choose instead?"
            ],
            'mi': [
                "It sounds like you have a strong desire to make a change, even though it's hard. What has helped you stay strong so far? Remember your inner strengths and the reasons why you started this journey.",
                "I admire your decision to work on this. What are the benefits of changing this habit, and what are the consequences if you don't? The choice is yours, and I know you have the capacity to choose well.",
                "Change is a journey, and your presence here proves you want better for yourself. Tell me: what is the smallest, most manageable step you are willing to take today to reach your goal?"
            ],
            'mindfulness': [
                "Relax and focus on the present moment. Let's practice a breathing exercise: inhale through your nose for 4 seconds, hold for 7 seconds, and exhale slowly through your mouth for 8 seconds. How do you feel now?",
                "Slow down and bring your awareness back to where you are. Close your eyes for a moment, list three sounds you can hear in your environment, and tell yourself: 'I am safe, and I am breathing.'",
                "When your mind starts racing, anchor yourself in your physical body. Feel your feet on the floor, relax your shoulders, and notice the rhythm of your breath. Let's sit with this quiet moment."
            ],
            'habit_science': [
                "Building habits isn't just about willpower; it's about systems and streaks. Let's define one tiny action you can perform at the exact same time every day to establish a strong habit loop.",
                "Congratulations on keeping your streak alive! If you slip up, remember it's not a failure. Habit formation is about consistency over time. Let's select one small routine we can perform right now.",
                "To prevent slipping back into old patterns like porn or alcohol, let's redesign your environment. Instead of going to your room alone with your phone, leave the phone in another room and read a book."
            ],
            'positive_psychology': [
                "Let's focus on three positive things that happened to you this week, no matter how small. Practicing gratitude helps shift our focus and builds emotional resilience.",
                "You possess unique strengths and capabilities. Let's reframe how you see yourself: you are a survivor who has overcome difficulties before. Today is a fresh opportunity to grow.",
                "In this journey, celebrating small victories is crucial. Writing down what you did well today reinforces positive neural pathways and reminds you of your progress."
            ],
            'crisis_support': [
                "I hear how much pain you are in right now, and I respect your feelings. Please know that your life is extremely valuable. If you are in immediate danger, please contact emergency services (like 114 in Rwanda) or go to the nearest hospital. You are not alone.",
                "This overwhelming pain might make you feel like giving up, but support and hope are available. Please reach out to emergency helplines, family, or trusted community members right now. I am here to help you breathe and stay safe.",
                "I understand things are incredibly tough right now, but your safety is the absolute priority. Please reach out to professionals who can support you. Call 114 or contact your local clinic immediately. Just breathe slowly."
            ]
        },
        'swa': {
            'cbt': [
                "Nakusikia. Hebu tuyakabili mawazo haya. Badala ya kufikiria 'sitawahi kupita kwenye hili', tunaweza kuliona hili kama kikwazo cha muda tu ambacho tunaweza kukitatua hatua kwa hatua. Inakuwaje?",
                "Mawazo yetu yanaathiri moja kwa moja hisia zetu. Hebu tutathmini imani hii hasi: je, ni kweli kabisa, au ni wasiwasi unaokudanganya? Hebu tuandike kauli moja chanya mbadala.",
                "Vuta pumzi ndefu. Unachohisi sasa hivi si cha kudumu. CBT inatufundisha kubadilisha mawazo potofu na kuweka mawazo ya kweli. Ungependa tujaribu zoezi hili pamoja?"
            ],
            'act': [
                "Jaribu kuruhusu wasiwasi huo au hamu hiyo iwepo badala ya kupigana nayo. Ni majibu ya asili ya mwanadamu. Weka mkono kwenye kifua chako, tambua wimbi hilo, na ujitolee kufanya jambo linaloendana na maadili yako leo.",
                "Katika maisha, kuna mambo ambayo hatuwezi kuyabadilisha, lakini tunaweza kudhibiti jinsi tunavyoamua kutenda. Kukubali hisia zako kunapunguza mapambano ya ndani. Hebu tuzingatie yale yaliyo muhimu kwako leo—afya yako au wapendwa wako.",
                "Katika Tiba ya Kukubali na Kujitolea (ACT), tunatambua hamu bila kuitendea kazi. Hamu ya kunywa au kutazama ponografia ni hisia tu. Ni hatua gani inayoendana na maadili yako utakayochagua badala yake?"
            ],
            'mi': [
                "Inaonekana una nia thabiti ya kufanya mabadiliko, ingawa ni vigumu. Ni nini kimekusaidia kukaa imara hadi sasa? Kumbuka nguvu zako za ndani na sababu zilizokufanya uanzishe safari hii.",
                "Nazungumza kwa pongezi uamuzi wako wa kufanyia kazi hili. Ni faida gani za kubadilisha tabia hii, na ni matokeo gani ikiwa hutaibadilisha? Chaguo ni lako, na najua una uwezo wa kuchagua vizuri.",
                "Mabadiliko ni safari, na uwepo wako hapa unathibitisha unataka mema zaidi kwako. Niambie: ni hatua gani ndogo zaidi uliyo tayari kuchukua leo ili kufikia lengo lako?"
            ],
            'mindfulness': [
                "Tulia na uzingatie wakati uliopo. Hebu tufanye zoezi la kupumua: vuta pumzi kupitia pua yako kwa sekunde 4, shikilia kwa sekunde 7, na utoe polepole kupitia mdomo kwa sekunde 8. Unajisikiaje sasa?",
                "Punguza mwendo na urudishe umakini wako pale ulipo sasa. Funga macho yako kwa muda, taja sauti tatu unazoweza kusikia katika mazingira yako, na ujiambie: 'Niko salama, na ninapumua.'",
                "Akili yako inapoanza kukimbia, jielekeze kwenye mwili wako wa kimwili. Hisi miguu yako kwenye sakafu, legeza mabega yako, na utambue mapigo ya pumzi yako. Hebu tuketi na wakati huu wa utulivu."
            ],
            'habit_science': [
                "Kujenga tabia si tu kuhusu nguvu za utashi; ni kuhusu mifumo na mfululizo (streaks). Hebu tufafanue hatua moja ndogo unayoweza kufanya kwa wakati mmoja kila siku ili kuanzisha tabia thabiti.",
                "Hongera kwa kuendeleza mfululizo wako wa mafanikio! Ukiteleza, kumbuka sio kushindwa. Uundaji wa tabia ni kuhusu uthabiti kwa muda mrefu. Hebu tuchague ratiba moja ndogo ya kufanya sasa hivi.",
                "Ili kuzuia kurudi kwenye tabia za zamani kama picha za ngono au pombe, hebu tubadilishe mazingira yako. Badala ya kwenda chumbani kwako peke yako na simu, acha simu chumba kingine na usome kitabu."
            ],
            'positive_psychology': [
                "Hebu tuzingatie mambo matatu mazuri yaliyokutokea wiki hii, hata yawe madogo kiasi gani. Kufanya shukrani kunasaidia kubadilisha mtazamo wetu na kujenga ustahimilivu wa kihisia.",
                "Una nguvu na uwezo wa kipekee. Hebu tubadilishe jinsi unavyojiona: wewe ni mshindi ambaye ameshinda shida hapo awali. Leo ni fursa mpya ya kukua.",
                "Katika safari hii, kusherehekea ushindi mdogo ni muhimu sana. Kuandika uliyofanya vizuri leo kunaimarisha njia chanya za neva na kukukumbusha maendeleo yako."
            ],
            'crisis_support': [
                "Nasikia maumivu makali uliyonayo sasa hivi, na ninaheshimu hisia zako. Tafadhali jua kwamba maisha yako ni ya thamani sana. Kama uko kwenye hatari ya haraka, wasiliana na huduma za dharura (kama 114 nchini Rwanda) au nenda hospitali ya karibu. Hauko peke yako.",
                "Maumivu haya makali yanaweza kukufanya uhisi kutaka kukata tamaa, lakini msaada na tumaini vipo. Tafadhali wasiliana na nambari za msaada, familia, au wanajamii wanaoaminika sasa hivi. Niko hapa kukusaidia kupumua na kukaa salama.",
                "Naelewa mambo ni magumu sana sasa hivi, lakini usalama wako ndio kipaumbele cha kwanza kabisa. Tafadhali wasiliana na wataalamu wanaoweza kukusaidia. Piga 114 au wasiliana na kliniki ya karibu mara moja. Pumua polepole."
            ]
        },
        'fra': {
            'cbt': [
                "Je vous entends. Essayons de remettre en question ces pensées. Au lieu de penser 'Je n'y arriverai jamais', nous pouvons voir cela comme un obstacle temporaire que nous pouvons surmonter étape par étape. Qu'en pensez-vous ?",
                "Nos pensées influencent directement nos émotions. Evaluons cette croyance négative : est-elle absolument vraie, ou est-ce l'anxiété qui vous ment ? Écrivons une petite affirmation positive alternative.",
                "Prenez une grande inspiration. Ce que vous ressentez en ce moment n'est pas permanent. La TCC (CBT) nous apprend à remplacer les distorsions cognitives par des pensées réalistes. Souhaitez-vous faire cet exercice ensemble ?"
            ],
            'act': [
                "Essayez d'accueillir cette anxiété ou cette envie au lieu de la combattre. C'est une réaction humaine naturelle. Posez une main sur votre poitrine, observez la vague et engagez-vous dans une action en accord avec vos valeurs aujourd'hui.",
                "Dans la vie, il y a des choses que nous ne pouvons pas changer, mais nous pouvons contrôler la façon dont nous réagissons. Accepter vos sentiments réduit la lutte intérieure. Concentrons-nous sur ce qui compte vraiment pour vous aujourd'hui—votre santé ou vos proches.",
                "Dans la thérapie d'acceptation et d'engagement (ACT), nous reconnaissons les envies sans agir sous leur impulsion. L'envie de boire ou de regarder du porno n'est qu'une sensation. Quelle action basée sur vos valeurs choisirez-vous à la place ?"
            ],
            'mi': [
                "Il semble que vous ayez un fort désir de changement, même si c'est difficile. Qu'est-ce qui vous a aidé à rester fort jusqu'à présent ? Rappelez-vous vos forces intérieures et les raisons pour lesquelles vous avez commencé ce voyage.",
                "J'admire votre décision de travailler là-dessus. Quels sont les avantages de changer cette habitude, et quelles sont les conséquences si vous ne le faites pas ? Le choix vous appartient, et je sais que vous avez la capacité de bien choisir.",
                "Le changement est un voyage, et votre présence ici prouve que vous voulez le meilleur pour vous-même. Dites-moi : quelle est la étape la plus petite et la plus gérable que vous êtes prêt à franchir aujourd'hui pour atteindre votre objectif ?"
            ],
            'mindfulness': [
                "Détendez-vous et concentrez-vous sur le moment présent. Pratiquons un exercice de respiration : inspirez par le nez pendant 4 secondes, retenez votre souffle pendant 7 secondes et expirez lentement par la bouche pendant 8 secondes. Comment vous sentez-vous ?",
                "Ralentissez et ramenez votre conscience là où vous êtes. Fermez les yeux un instant, identifiez trois sons que vous entendez autour de vous et dites-vous : 'Je suis en sécurité et je respire.'",
                "Lorsque votre esprit s'emballe, ancres-vous dans votre corps physique. Sentez vos pieds sur le sol, détendez vos épaules et remarquez le rythme de votre respiration. Restons assis avec ce moment calme."
            ],
            'habit_science': [
                "Créer des habitudes n'est pas seulement une question de volonté ; c'est une question de systèmes et de régularité (streaks). Définissons une action minuscule que vous pouvez effectuer à la même heure chaque jour pour établir une routine solide.",
                "Félicitations pour avoir maintenu votre série d'habitudes ! Si vous faites un faux pas, n'oubliez pas que ce n'est pas un échec. La formation d'habitudes est une question de régularité dans le temps. Choisissons une petite routine à exécuter dès maintenant.",
                "Pour éviter de retomber dans de vieux schémas comme le porno ou l'alcool, modifions votre environnement. Au lieu d'aller seul dans votre chambre avec votre téléphone, laissez-le dans une autre pièce et lisez un livre."
            ],
            'positive_psychology': [
                "Concentrons-nous sur trois choses positives qui vous sont arrivées cette semaine, aussi petites soient-elles. Pratiquer la gratitude aide à changer notre perspective et renforce la résilience émotionnelle.",
                "Vous possédez des forces et des capacités uniques. Recadrons la façon dont vous vous voyez : vous êtes un survivant qui a surmonté des difficultés par le passé. Aujourd'hui est une nouvelle opportunité de grandir.",
                "Dans ce voyage, célébrer les petites victoires est crucial. Écrire ce que vous avez bien fait aujourd'hui renforce les connexions neuronales positives et vous rappelle vos progrès."
            ],
            'crisis_support': [
                "J'entends à quel point votre douleur est grande en ce moment, et je respecte vos sentiments. Sachez que votre vie a une valeur immense. Si vous êtes en danger immédiat, veuillez contacter les services d'urgence (comme le 114 au Rwanda) ou vous rendre à l'hôpital le plus proche. Vous n'êtes pas seul.",
                "Cette douleur accablante peut vous donner envie d'abandonner, mais de l'aide et de l'espoir sont disponibles. Veuillez contacter des lignes d'assistance d'urgence, votre famille ou des membres de confiance de votre communauté dès maintenant. Je suis là pour vous aider à respirer et à rester en sécurité.",
                "Je comprends que les choses soient extrêmement difficiles en ce moment, mais votre sécurité est la priorité absolue. Veuillez vous adresser à des professionnels qui peuvent vous aider. Appelez le 114 ou contactez immédiatement votre clinique locale. Respirez lentement."
            ]
        }
    }
    
    # We will generate a rich set of examples.
    # To reach 2000+ examples, we will loop through each language, each category, and generate variations by combining prompt and response elements.
    
    dataset = []
    
    # Target examples count: ~2200 total (around 550 per language)
    # Per language, we have 10 categories.
    # To get 550 per language, we need about 55 examples per category per language.
    
    for lang in languages:
        for cat, user_msgs in prompts[lang].items():
            # For each category, we have 4 base user messages.
            # We want to generate ~55 training examples for this combination.
            # We will use random combinations of user messages, wrappers/connectors, techniques, responses, and suffixes.
            
            # Suffixes based on language
            if lang == 'kin':
                suffixes = [
                    "Ndahari ku bwawe.", "Komeza uhumeke neza.", "Turikumwe.", 
                    "Wicika intege.", "Ibyiza biri imbere.", "Shyira umutima mu nda."
                ]
                system_prompt = (
                    "Uri tian-rw1, umufasha w'ubuzima bwo mu mutwe n'ibyiyumvo mu Rwanda n'Afurika y'Iburasirazuba. "
                    "Fasha umukoresha binyuze mu kiganiro cyiza kandi cy'ubaha."
                )
            elif lang == 'swa':
                suffixes = [
                    "Niko hapa kwa ajili yako.", "Endelea kupumua vizuri.", "Tuko pamoja.", 
                    "Usikate tamaa.", "Mambo mazuri yanakuja.", "Tulia moyo wako."
                ]
                system_prompt = (
                    "Wewe ni tian-rw1, msaidizi wa afya ya akili na ustawi wa kihisia nchini Rwanda na Afrika Mashariki. "
                    "Msaidie mtumiaji kupitia mazungumzo ya huruma na heshima."
                )
            elif lang == 'fra':
                suffixes = [
                    "Je suis là pour vous.", "Continuez à respirer calmement.", "Nous sommes ensemble.", 
                    "Ne perdez pas espoir.", "De meilleures choses sont à venir.", "Gardez l'esprit serein."
                ]
                system_prompt = (
                    "Vous êtes tian-rw1, un assistant de santé mentale et de bien-être émotionnel au Rwanda et en Afrique de l'Est. "
                    "Aidez l'utilisateur par une conversation empathique et respectueuse."
                )
            else: # eng
                suffixes = [
                    "I am here for you.", "Keep breathing well.", "We are in this together.", 
                    "Don't lose hope.", "Better days are ahead.", "Keep your mind at peace."
                ]
                system_prompt = (
                    "You are tian-rw1, an AI mental wellness and emotional support agent for Rwanda and East Africa. "
                    "Support the user with empathy, active listening, and respect."
                )
            
            # Select techniques relevant for this category
            # Crisis support category ONLY gets crisis_support responses
            if cat == 'crisis_support':
                available_techs = ['crisis_support']
            else:
                available_techs = ['cbt', 'act', 'mi', 'mindfulness', 'habit_science', 'positive_psychology']
            
            # Generate 55 samples
            for i in range(56):
                user_base = random.choice(user_msgs)
                tech = random.choice(available_techs)
                
                # Retrieve therapeutic response template
                if cat == 'crisis_support':
                    resp_template = random.choice(responses[lang]['crisis_support'])
                else:
                    resp_template = random.choice(responses[lang][tech])
                
                # Connectors and prefixes for variation
                if lang == 'kin':
                    prefixes = ["Muraho! ", "", "Mwaramutse. ", "Ese uzi ko ", "Ni ukuri, ", "Nyamuneka mbwira, "]
                    middles = [" nzi ko bitoroshye ariko ", " ", ", ubu ngubu ", " ndumva ", " ndetse "]
                elif lang == 'swa':
                    prefixes = ["Habari! ", "", "Jambo. ", "Hakika, ", "Tafadhali niambie, ", "Ni hivi: "]
                    middles = [" najua si rahisi lakini ", " ", ", sasa hivi ", " nahisi ", " na pia "]
                elif lang == 'fra':
                    prefixes = ["Bonjour ! ", "", "S'il vous plaît, ", "En fait, ", "Dites-moi, ", "C'est vrai que "]
                    middles = [" je sais que ce n'est pas facile mais ", " ", ", actuellement ", " je me sens ", " et aussi "]
                else: # eng
                    prefixes = ["Hello! ", "", "Please tell me, ", "Honestly, ", "Lately, ", "Right now, "]
                    middles = [" I know it's not easy but ", " ", ", currently ", " I feel ", " and also "]
                
                prefix = random.choice(prefixes)
                middle = random.choice(middles)
                suffix = random.choice(suffixes)
                
                # Assemble user message
                # Mix user_base with middle to create diverse sentence structures
                user_msg = f"{prefix}{user_base.replace('I ', 'I' + middle).replace('Je ', 'Je' + middle).replace('Ndi ', 'Ndi' + middle).replace('Nahisi ', 'Nahisi' + middle)}"
                user_msg = user_msg.replace("  ", " ").strip()
                
                # Assemble AI response
                ai_resp = f"{resp_template} {suffix}"
                
                # Format to conversational system-user-assistant structure
                dataset.append({
                    "language": lang,
                    "category": cat,
                    "technique": tech,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_msg},
                        {"role": "assistant", "content": ai_resp}
                    ]
                })

    # Shuffle dataset
    random.shuffle(dataset)
    
    # Ensure folder structure exists
    os.makedirs("./tian-data", exist_ok=True)
    dataset_path = "./tian-data/tian_rw1_dataset.json"
    
    with open(dataset_path, "w", encoding="utf-8") as f:
        json.dump(dataset, f, ensure_ascii=False, indent=2)
        
    print(f"🎉 Successfully generated {len(dataset)} examples in the tian-rw1 dataset!")
    print(f"💾 Saved dataset to: {dataset_path}")

if __name__ == "__main__":
    generate_tian_dataset()

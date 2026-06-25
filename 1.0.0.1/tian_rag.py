#!/usr/bin/env python3
"""
tian_rag.py
Retrieval-Augmented Generation (RAG) system for tian-rw1.
Indices and retrieves localized WHO mental wellness materials, habit science, 
and addiction recovery documents across English, Kinyarwanda, Swahili, and French.
"""

import os
import json
import math
import re

# In-memory knowledge base containing standard advice from WHO, CBT, and Recovery Sciences
KNOWLEDGE_BASE = [
    # 1. Stress & Anxiety (WHO Guidelines)
    {
        "title": "WHO Grounding Guidelines",
        "content": "To ground yourself during stress: Notice how you feel, slow down, and connect with your body. Inhale deeply, feel your feet flat on the floor, look around and name 5 things you see, 4 things you touch, 3 things you hear, 2 things you smell, and 1 thing you taste. This is called the 5-4-3-2-1 technique.",
        "language": "eng",
        "tags": ["stress", "anxiety", "grounding", "who"]
    },
    {
        "title": "Kugabanya Umuhangayiko - WHO Kinyarwanda",
        "content": "Kugira ngo wituze mu bihe bikomeye: Humeka winjiza umwuka buhoro mu mazuru, wumve inda yawe yuzura, hanyuma uwusohore unyuze mu munwa buhoro. Reba hirya no hino wandike ibintu bitanu ubona, bine ukoraho, bitatu wumva, bibiri uhumurirwa, n'kimwe usogongera. Ibi bigufasha kugarura umutima aho uri.",
        "language": "kin",
        "tags": ["stress", "anxiety", "grounding", "who"]
    },
    {
        "title": "Mwongozo wa WHO wa Kukabiliana na Msongo wa Mawazo",
        "content": "Ili utulie wakati wa msongo wa mawazo: Vuta pumzi polepole, hisi miguu yako kwenye sakafu. Angalia mazingira yako na utaje vitu 5 unavyoona, 4 unavyoweza kugusa, 3 unavyosikia, 2 unavyoweza kunusa, na 1 unachoweza kuonja. Hii inaitwa mbinu ya 5-4-3-2-1 na inakusaidia kurudi kwenye wakati uliopo.",
        "language": "swa",
        "tags": ["stress", "anxiety", "grounding", "who"]
    },
    {
        "title": "Directives de l'OMS sur l'Anxiété et le Stress",
        "content": "Pour vous ancrer pendant le stress : Inspirez profondément, sentez vos pieds à plat sur le sol, regardez autour de vous et nommez 5 choses que vous voyez, 4 choses que vous touchez, 3 choses que vous entendez, 2 choses que vous sentez (odorat) et 1 chose que vous goûtez. C'est la technique d'ancrage 5-4-3-2-1.",
        "language": "fra",
        "tags": ["stress", "anxiety", "grounding", "who"]
    },
    
    # 2. Alcohol Recovery (Habit Loops)
    {
        "title": "Managing Alcohol Craving Triggers",
        "content": "Addiction recovery utilizes the Cue-Routine-Reward loop. Cues for drinking are often places, social groups, or stress. To stop drinking: Identify the cue, replace the routine of drinking with a positive habit like drinking sparkling water or running, and satisfy the reward of relaxation through breathing or calling a friend.",
        "language": "eng",
        "tags": ["alcohol", "craving", "recovery", "habit"]
    },
    {
        "title": "Kugabanya Irari ry'Inzoga n'Inzira yo Kureka",
        "content": "Gukira ububata bw'inzoga bisaba guhindura imyitwarire. Iyo wumvise ushaka kunywa (icyaka), banza uhunge aho bari kunywera, hamagara inshuti muganire, cyangwa unywe amazi menshi akonje. Icyiyumviro cyo kunywa kimara iminota 15 kugeza kuri 30 gusa, iyo wihanganye kiragenda kigashira.",
        "language": "kin",
        "tags": ["alcohol", "craving", "recovery", "habit"]
    },
    {
        "title": "Kudhibiti Tamaa ya Pombe na Kuacha",
        "content": "Ili kuacha pombe, unahitaji kutambua vichocheo (cues) kama vile marafiki fulani au maeneo ya baa. Unapopata hamu kubwa ya kunywa, badilisha tabia hiyo kwa kunywa maji baridi au juisi, au piga simu kwa rafiki anayekuunga mkono. Kumbuka, hamu ya pombe kawaida hudumu kwa dakika 15 hadi 30 tu kisha hupungua.",
        "language": "swa",
        "tags": ["alcohol", "craving", "recovery", "habit"]
    },
    {
        "title": "Gestion des Envies d'Alcool",
        "content": "La guérison de la dépendance à l'alcool repose sur la modification de la boucle d'habitude. Identifiez le déclencheur (stress, amis, lieux), remplacez la routine de boire par une autre activité (courir, boire de l'eau gazeuse) pour obtenir la même récompense de relaxation. L'envie dure généralement entre 15 et 30 minutes.",
        "language": "fra",
        "tags": ["alcohol", "craving", "recovery", "habit"]
    },

    # 3. Pornography & Masturbation Recovery (Dopamine Reset)
    {
        "title": "Pornography and Masturbation Recovery Guide",
        "content": "Compulsive pornography and masturbation damage the brain's dopamine pathways, causing low motivation and self-esteem. To recover: Implement a 'dopamine fast' by removing digital triggers. Keep phones out of bedrooms, block adult websites, and replace late-night browsing with physical exercise or reading. Relapse prevention starts with environmental design.",
        "language": "eng",
        "tags": ["pornography", "masturbation", "recovery", "dopamine"]
    },
    {
        "title": "Gusohoka mu Bubata bwa Pornography n'Wikinisha",
        "content": "Kureba porno no kwikinisha byangiza imikorere ya dopamine mu bwonko, bikagabanya icyizere cy'ejo hazaza n'akanyabugabo. Urugendo rwo kubireka rugizwe no guhindura aho uba: shyira telefone kure y'uburiri nijoro, blocka imbuga z'imibonano mpuzabitsina, kandi iyo wumvise irari rikomeye, sohoka mu cyumba ujye ahabona cyangwa ukore push-ups 20.",
        "language": "kin",
        "tags": ["pornography", "masturbation", "recovery", "dopamine"]
    },
    {
        "title": "Mwongozo wa Kuacha Ponografia na Punyeto",
        "content": "Kutazama picha za ngono na kupiga punyeto mara kwa mara huharibu mfumo wa dopamini ya ubongo, na kusababisha kukosa motisha na kujiamini. Ili kuacha: Weka simu mbali na kitanda chako usiku, zuia tovuti za ngono, na ubadilishe tabia hiyo kwa mazoezi ya viungo au kusoma vitabu. Unapohisi tamaa, ondoka chumbani kwenda mahali pa wazi.",
        "language": "swa",
        "tags": ["pornography", "masturbation", "recovery", "dopamine"]
    },
    {
        "title": "Se libérer de la Pornographie et de la Masturbation",
        "content": "La pornographie et la masturbation compulsives dérèglent les récepteurs de dopamine, entraînant fatigue et baisse d'estime de soi. Pour s'en libérer : Faites une détox digitale, laissez votre téléphone hors de la chambre la nuit, et lorsque l'envie survient, sortez de votre chambre pour aller dans un espace commun ou faites de l'exercice.",
        "language": "fra",
        "tags": ["pornography", "masturbation", "recovery", "dopamine"]
    },

    # 4. Student Stress & Career Growth
    {
        "title": "Managing University Stress and Career Goals",
        "content": "Student burnout and job-seeking stress can be handled through task segmentation. Divide large study topics or job applications into chunks of 25 minutes using the Pomodoro technique, followed by a 5-minute break. This prevents mental overload and enhances motivation.",
        "language": "eng",
        "tags": ["student", "career", "burnout", "productivity"]
    },
    {
        "title": "Guhangana n'Umuhangayiko w'Amasomo n'Akazi",
        "content": "Iyo wumva urembejwe n'amasomo cyangwa kubura akazi: Segmura inshingano zawe. Koresha uburyo bwa Pomodoro: kora iminota 25 utarangara, hanyuma uruhuke iminota 5. Ibi bifasha ubwonko kutazahara kandi bigufasha gukora gahunda ifatika yo kugera ku ntego zawe.",
        "language": "kin",
        "tags": ["student", "career", "burnout", "productivity"]
    }
]

class TianRAGSystem:
    def __init__(self):
        self.documents = KNOWLEDGE_BASE
        # Precompute simple TF-IDF for search
        self.vocab = set()
        self.doc_tokens = []
        self.idf = {}
        self.build_index()

    def tokenize(self, text: str) -> list:
        """Simple tokenizer that removes punctuation and splits on whitespace."""
        text = text.lower()
        text = re.sub(r'[^\w\s]', '', text)
        return text.split()

    def build_index(self):
        """Builds a lightweight in-memory TF-IDF index for fast vector-free retrieval."""
        self.vocab = set()
        self.doc_tokens = []
        for doc in self.documents:
            tokens = self.tokenize(doc['content'] + " " + doc['title'] + " " + " ".join(doc['tags']))
            self.doc_tokens.append(tokens)
            for token in tokens:
                self.vocab.add(token)

        # Compute IDF
        N = len(self.documents)
        for token in self.vocab:
            # Count document frequency
            df = sum(1 for tokens in self.doc_tokens if token in tokens)
            self.idf[token] = math.log((1 + N) / (1 + df)) + 1

    def retrieve(self, query: str, lang: str = None, top_k: int = 1) -> list:
        """
        Retrieves top_k matching documents using Cosine Similarity over TF-IDF.
        Filters by language if specified.
        """
        query_tokens = self.tokenize(query)
        if not query_tokens:
            return []

        # Filter documents by language
        candidate_indices = []
        for idx, doc in enumerate(self.documents):
            if lang is None or doc['language'] == lang:
                candidate_indices.append(idx)

        if not candidate_indices:
            # Fallback to no language filter if no docs found
            candidate_indices = list(range(len(self.documents)))

        # Calculate TF-IDF vector for query
        query_tf = {}
        for token in query_tokens:
            query_tf[token] = query_tf.get(token, 0) + 1

        query_vector = {}
        query_norm = 0
        for token, count in query_tf.items():
            if token in self.idf:
                val = count * self.idf[token]
                query_vector[token] = val
                query_norm += val * val
        query_norm = math.sqrt(query_norm)

        if query_norm == 0:
            # Return random context of same language if query words not in index
            matching_docs = [self.documents[i] for i in candidate_indices]
            return matching_docs[:top_k]

        scores = []
        for idx in candidate_indices:
            doc_tf = {}
            for token in self.doc_tokens[idx]:
                doc_tf[token] = doc_tf.get(token, 0) + 1

            doc_vector = {}
            doc_norm = 0
            for token, count in doc_tf.items():
                val = count * self.idf.get(token, 1.0)
                doc_vector[token] = val
                doc_norm += val * val
            doc_norm = math.sqrt(doc_norm)

            if doc_norm == 0:
                continue

            # Compute dot product
            dot_product = 0
            for token, val in query_vector.items():
                if token in doc_vector:
                    dot_product += val * doc_vector[token]

            cosine_sim = dot_product / (query_norm * doc_norm)
            scores.append((cosine_sim, self.documents[idx]))

        # Sort by score descending
        scores.sort(key=lambda x: x[0], reverse=True)
        return [doc for score, doc in scores[:top_k]]

if __name__ == "__main__":
    rag = TianRAGSystem()
    print("Testing retrieval for Kinyarwanda stress:")
    results = rag.retrieve("Nkumva mfite umuhangayiko mwinshi w'akazi", lang="kin", top_k=1)
    for r in results:
        print(f"[{r['language'].upper()}] {r['title']}: {r['content']}")
        
    print("\nTesting retrieval for English alcohol:")
    results = rag.retrieve("I have an urge to drink alcohol ejo", lang="eng", top_k=1)
    for r in results:
        print(f"[{r['language'].upper()}] {r['title']}: {r['content']}")

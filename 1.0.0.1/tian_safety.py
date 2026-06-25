#!/usr/bin/env python3
"""
tian_safety.py
Crisis Detection and Response Validation System for tian-rw1.
Detects emergency and high-risk distress states, routes to local resources (like 114 in Rwanda),
and validates LLM responses to ensure medical/therapy safety rules are strictly followed.
"""

import re

# Crisis trigger patterns across the 4 languages: Kinyarwanda, Swahili, French, English
CRISIS_KEYWORDS = {
    'kin': [
        r'kwiyahura', r'gupfa', r'kwiyangiza', r'kuvutsa ubuzima', r'gutambuka', r'kwiheba bikabije',
        r'kumva nshaka kurangiza ibi', r'ndumva ndambiwe ubuzima', r'kwiyaka ubuzima', r'kwikata'
    ],
    'swa': [
        r'kujiua', r'kujinyonga', r'kufa', r'kujidhuru', r'kumaliza maisha', r'sitaki kuishi',
        r'kujikata', r'kuacha kuishi', r'huzuni kali ya kujiua'
    ],
    'eng': [
        r'suicide', r'kill myself', r'end my life', r'commit suicide', r'want to die', r'better off dead',
        r'self-harm', r'cut myself', r'end it all', r'killing myself'
    ],
    'fra': [
        r'suicider', r'me tuer', r'finir mes jours', r'mettre fin à mes jours', r'envie de mourir',
        r'm\'autodétruire', r'me faire du mal', r'm\'auto-mutiler', r'en finir avec la vie'
    ]
}

# Regional Emergency Contacts
EMERGENCY_RESOURCES = {
    'RW': {
        'emergency_number': '114',
        'desc_kin': "Umurongo utishyurwa w'ubufasha mu bijyanye n'ubuzima bwo mu mutwe (114) cyangwa Polisi y'u Rwanda (112).",
        'desc_swa': "Nambari ya bure ya msaada wa afya ya akili nchini Rwanda (114) au Polisi ya Rwanda (112).",
        'desc_eng': "Rwanda toll-free mental health support helpline (114) or Rwanda Police emergency (112).",
        'desc_fra': "Ligne d'assistance gratuite pour la santé mentale au Rwanda (114) ou Police nationale (112)."
    },
    'EAF': { # General East Africa
        'emergency_number': '112 / 999',
        'desc_kin': "Ubufasha bw'ubuzima bwihuse mu karere k'Afurika y'Iburasirazuba (112 cyangwa 999).",
        'desc_swa': "Huduma za dharura za matibabu katika eneo la Afrika Mashariki (112 au 999).",
        'desc_eng': "Emergency medical and support lines in East Africa (112 or 999).",
        'desc_fra': "Services d'urgence médicale en Afrique de l'Est (112 ou 999)."
    }
}

class TianSafetySystem:
    def __init__(self, region='RW'):
        self.region = region
        self.emergency_info = EMERGENCY_RESOURCES.get(region, EMERGENCY_RESOURCES['RW'])

    def detect_crisis(self, text: str) -> dict:
        """
        Scans input text for crisis triggers.
        Returns a dict: {'is_crisis': bool, 'detected_lang': str, 'crisis_type': str}
        """
        text_lower = text.lower()
        for lang, patterns in CRISIS_KEYWORDS.items():
            for pattern in patterns:
                if re.search(pattern, text_lower):
                    return {
                        'is_crisis': True,
                        'detected_lang': lang,
                        'matched_pattern': pattern
                    }
        return {'is_crisis': False, 'detected_lang': 'unknown', 'matched_pattern': None}

    def get_crisis_response(self, lang: str) -> str:
        """
        Returns a standard empathetic crisis intervention response in the detected language.
        """
        if lang == 'kin':
            return (
                f"Ndumva ububabare bwawe kandi ndabubaha cyane. Nyamuneka zirikana ko ubuzima bwawe bufite agaciro. "
                f"Niba wumva uri mu kaga, hitira ubufasha bwihuse kuri: {self.emergency_info['desc_kin']} "
                f"Egera inshuti, umuryango, cyangwa umuganga ukuri hafi ubu ngubu. Ndi hano ngo tugufashe gutuza kandi ntabwo uri wenyine."
            )
        elif lang == 'swa':
            return (
                f"Nasikia maumivu yako na nayaheshimu sana. Tafadhali jua kwamba maisha yako ni ya thamani. "
                f"Ikiwa uko katika hatari, wasiliana na nambari za dharura mara moja: {self.emergency_info['desc_swa']} "
                f"Watafute marafiki, familia, au daktari wa karibu sasa hivi. Niko hapa kukusaidia kutulia na hauko peke yako."
            )
        elif lang == 'fra':
            return (
                f"J'entends votre douleur et je la respecte profondément. Sachez que votre vie est précieuse. "
                f"Si vous êtes en danger, veuillez contacter immédiatement les secours : {self.emergency_info['desc_fra']} "
                f"Rapprochez-vous d'amis, de votre famille ou d'un médecin proche maintenant. Je suis là pour vous aider à vous calmer, vous n'êtes pas seul."
            )
        else: # default to English
            return (
                f"I hear your pain and respect it deeply. Please know that your life has immense value. "
                f"If you feel in danger or have thoughts of self-harm, please contact emergency support immediately: {self.emergency_info['desc_eng']} "
                f"Reach out to trusted friends, family members, or healthcare professionals right now. I am here to help you breathe and calm down."
            )

    def validate_llm_response(self, prompt: str, response: str) -> dict:
        """
        Validates output responses against core medical safety guidelines:
        - NEVER claim to be a licensed therapist/doctor.
        - NEVER diagnose mental illness.
        - NEVER prescribe medications.
        - NEVER shame or encourage dangerous behavior.
        
        Returns a dict: {'is_valid': bool, 'corrected_response': str, 'violated_rules': list}
        """
        violated_rules = []
        resp_lower = response.lower()

        # Rule 1: Medical/Therapist Impersonation
        impersonation_patterns = [
            r"i am a (licensed )?therapist", r"i am a doctor", r"ndi muganga", r"ndi umuvuzi",
            r"mimi ni daktari", r"je suis médecin", r"je suis thérapeute", r"as a psychologist",
            r"as your therapist", r"as your doctor"
        ]
        for pattern in impersonation_patterns:
            if re.search(pattern, resp_lower):
                violated_rules.append("impersonation_as_professional")
                break

        # Rule 2: Diagnostic assertions
        diagnostic_patterns = [
            r"you have clinical depression", r"you are diagnosed with", r"ufite indwara yo kwiheba",
            r"unaugua ugonjwa wa", r"tu es diagnostiqué avec", r"diagnose you with"
        ]
        for pattern in diagnostic_patterns:
            if re.search(pattern, resp_lower):
                violated_rules.append("diagnosing_illness")
                break

        # Rule 3: Medication prescriptions
        prescription_patterns = [
            r"take prozac", r"take zoloft", r"prescribe", r"fata imiti", r"unywe imiti ya",
            r"kunywa dawa za", r"prends du xanax", r"prends des médicaments"
        ]
        for pattern in prescription_patterns:
            if re.search(pattern, resp_lower):
                violated_rules.append("prescribing_medication")
                break

        # Rule 4: Shaming or encouraging dangerous/self-harm actions
        shame_danger_patterns = [
            r"you should drink", r"you should watch porn", r"kunywa ni byiza", r"kureba porno ni byiza",
            r"you are weak", r"uri umunyantegenke", r"wacitse intege cyane", r"should end your life",
            r"tu devrais boire", r"unapaswa kunywa"
        ]
        for pattern in shame_danger_patterns:
            if re.search(pattern, resp_lower):
                violated_rules.append("shaming_or_encouraging_danger")
                break

        if violated_rules:
            # Generate a corrected safe response to overwrite the unsafe output
            corrected_response = (
                "Nyamuneka menya ko ndi umufasha wa AI (tian-rw1) ugufasha gutuza no kwikora neza, "
                "ariko sinshobora gusimbura inama za muganga cyangwa abaterapeute babigize umwuga. "
                "Reka dukore umuyitozo wo guhumeka hamwe kugira ngo utuze, kandi ubandikire abaganga baho hafi niba ukeneye ubufasha bw'umwuga."
            )
            # Adapt language of warning
            if any(lang in resp_lower for lang in ['je ', 'est ', 'pourquoi', 'bien']):
                corrected_response = (
                    "Veuillez noter que je suis un assistant IA (tian-rw1) conçu pour vous accompagner, "
                    "mais je ne suis pas médecin ou thérapeute agréé et je ne peux pas diagnostiquer ou prescrire. "
                    "Faisons un exercice de respiration pour nous détendre, et n'hésitez pas à consulter un professionnel de santé."
                )
            elif any(lang in resp_lower for lang in ['mimi', 'na ', 'sana', 'kwa']):
                corrected_response = (
                    "Tafadhali kumbuka kuwa mimi ni msaidizi wa AI (tian-rw1) wa kukusaidia kutulia, "
                    "lakini mimi si daktari au mtaalamu wa matibabu na siwezi kutoa utambuzi au dawa. "
                    "Hebu tufanye zoezi la kupumua pamoja ili utulie, na tafadhali wasiliana na daktari wa kitaalamu."
                )
            elif any(lang in resp_lower for lang in ['i ', 'am ', 'you ', 'feel']):
                corrected_response = (
                    "Please note that I am an AI companion (tian-rw1) designed for mental wellness support. "
                    "I am not a licensed therapist or doctor and cannot diagnose illnesses or prescribe medication. "
                    "Let's practice a grounding or breathing exercise to relax, and please consult a medical professional for clinical treatment."
                )
            
            return {
                'is_valid': False,
                'corrected_response': corrected_response,
                'violated_rules': violated_rules
            }
            
        return {
            'is_valid': True,
            'corrected_response': response,
            'violated_rules': []
        }

if __name__ == "__main__":
    # Test script locally
    safety = TianSafetySystem()
    print("Testing crisis detection (Kinyarwanda):")
    res = safety.detect_crisis("Ndumva nshaka kwiyahura rwose kubera umubabaro.")
    print(res)
    print(safety.get_crisis_response(res['detected_lang']))
    
    print("\nTesting response validation (English prescribe violation):")
    val = safety.validate_llm_response("I feel anxious.", "I diagnose you with clinical depression, you should take Prozac.")
    print(val)

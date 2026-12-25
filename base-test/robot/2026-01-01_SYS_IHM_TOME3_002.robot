*** Settings ***
Documentation	@title: Fiche Robot du test SYS_IHM_TOME3_002
...	@author: L. Petit
...	@writingStatus: relu
...	@comment: cas limite
...	@requirements: SSS_TOME3_REQ_118, SSS_TOME3_REQ_071, SSS_TOME3_REQ_049, SSS_TOME3_REQ_070,
...	SSS_TOME3_REQ_075, ${exigences_cas_2}, SSS_TOME3_REQ_007, SSS_TOME3_REQ_061,
...	SSS_TOME3_REQ_065, ${exigences_cas_4}
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	200 ms
${exigences_cas_2}	SSS_TOME3_REQ_080,SSS_TOME3_REQ_095,SSS_TOME3_REQ_009,SSS_TOME3_REQ_091,SSS_TOME3_REQ_061,SSS_TOME3_REQ_010
${exigences_cas_4}	SSS_TOME3_REQ_075,SSS_TOME3_REQ_082,SSS_TOME3_REQ_010,SSS_TOME3_REQ_095

*** Test Cases ***
Rejouer la séquence opérateur 1
	Provoquer le cas dégradé
	Vérifier l'affichage de l'IHM	requirements=SSS_TOME3_REQ_118,SSS_TOME3_REQ_071,SSS_TOME3_REQ_049,SSS_TOME3_REQ_070,SSS_TOME3_REQ_075
	Provoquer le cas dégradé

Lancer le scénario nominal 2
	Contrôler les journaux	${DELAI}	requirements=${exigences_cas_2}	mode=nominal

Contrôler les journaux 3
	Lancer le scénario nominal	requirements=SSS_TOME3_REQ_007, SSS_TOME3_REQ_061, SSS_TOME3_REQ_065	mode=nominal

Lancer le scénario nominal 4
	Lancer le scénario nominal
	Lancer le scénario nominal	requirements=${exigences_cas_4}

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal

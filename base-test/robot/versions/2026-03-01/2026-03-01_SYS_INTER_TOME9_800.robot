*** Settings ***
Documentation	@title: Fiche Robot du test SYS_INTER_TOME9_800
...	@requirements: SSS_TOME10_REQ_028, SSS_TOME9_REQ_030, SSS_TOME10_REQ_033, SSS_TOME10_REQ_031,
...	SSS_TOME10_REQ_056
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	500 ms
${exigences_cas_2}	SSS_TOME10_REQ_056, SSS_TOME10_REQ_031, SSS_TOME10_REQ_033

*** Test Cases ***
Rejouer la séquence opérateur 1
	Couper puis rétablir la liaison	${DELAI}
	Couper puis rétablir la liaison	${DELAI}
	...	requirements=SSS_TOME10_REQ_028,SSS_TOME9_REQ_030,SSS_TOME10_REQ_033,SSS_TOME10_REQ_031	mode=nominal

Vérifier l'affichage de l'IHM 2
	Contrôler les journaux	${DELAI}	requirements=${exigences_cas_2}	retries=3
	Provoquer le cas dégradé

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal

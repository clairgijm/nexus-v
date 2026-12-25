*** Settings ***
Documentation	@title: Fiche Robot du test SYS_SECU_TOME10_001
...	@requirements: SSS_TOME10_REQ_041, SSS_TOME10_REQ_109, SSS_TOME10_REQ_032, SSS_TOME10_REQ_064,
...	SSS_TOME10_REQ_031, SSS_TOME10_REQ_039, SSS_TOME10_REQ_033, SSS_TOME10_REQ_097,
...	SSS_TOME10_REQ_069, SSS_TOME10_REQ_006, SSS_TOME10_REQ_038, SSS_TOME10_REQ_076
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	200 ms
${exigences_cas_4}	SSS_TOME10_REQ_006

*** Test Cases ***
Lancer le scénario nominal 1
	Couper puis rétablir la liaison	requirements=SSS_TOME10_REQ_041,SSS_TOME10_REQ_109,SSS_TOME10_REQ_032,SSS_TOME10_REQ_064,SSS_TOME10_REQ_031
	Lancer le scénario nominal

Provoquer le cas dégradé 2
	Couper puis rétablir la liaison	${DELAI}	requirements=SSS_TOME10_REQ_039, SSS_TOME10_REQ_033, SSS_TOME10_REQ_097	timeout=30
	Vérifier l'affichage de l'IHM
	Provoquer le cas dégradé

Provoquer le cas dégradé 3
	Rejouer la séquence opérateur	${DELAI}	requirements=SSS_TOME10_REQ_069, SSS_TOME10_REQ_031, SSS_TOME10_REQ_064, SSS_TOME10_REQ_032	retries=3

Couper puis rétablir la liaison 4
	Provoquer le cas dégradé	${DELAI}	requirements=${exigences_cas_4}, SSS_TOME10_REQ_038, SSS_TOME10_REQ_076, SSS_TOME10_REQ_039

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal

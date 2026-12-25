*** Settings ***
Documentation	@title: Fiche Robot du test SYS_IHM_TOME9_004
...	@author: P. Durand
...	@writingStatus: en cours
...	@requirements: ${exigences_cas_1}, SSS_TOME9_REQ_144, SSS_TOME9_REQ_013, SSS_TOME9_REQ_114,
...	SSS_TOME9_REQ_034, SSS_TOME9_REQ_146, SSS_TOME9_REQ_094, SSS_TOME9_REQ_010,
...	SSS_TOME9_REQ_092, SSS_TOME9_REQ_098, SSS_TOME9_REQ_088, SSS_TOME9_REQ_019
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	200 ms
${exigences_cas_1}	SSS_TOME9_REQ_024,SSS_TOME9_REQ_120,SSS_TOME9_REQ_088,SSS_TOME9_REQ_118

*** Test Cases ***
Vérifier l'affichage de l'IHM 1
	Contrôler les journaux	requirements=${exigences_cas_1}	timeout=30

Rejouer la séquence opérateur 2
	Couper puis rétablir la liaison
	Couper puis rétablir la liaison
	...	requirements=SSS_TOME9_REQ_144,SSS_TOME9_REQ_013,SSS_TOME9_REQ_114,SSS_TOME9_REQ_034,SSS_TOME9_REQ_146,SSS_TOME9_REQ_094
	Rejouer la séquence opérateur

Provoquer le cas dégradé 3
	Vérifier l'affichage de l'IHM	requirements=SSS_TOME9_REQ_094, SSS_TOME9_REQ_010, SSS_TOME9_REQ_092, SSS_TOME9_REQ_098, SSS_TOME9_REQ_088

Rejouer la séquence opérateur 4
	Couper puis rétablir la liaison
	Lancer le scénario nominal
	Contrôler les journaux	${DELAI}	requirements=SSS_TOME9_REQ_146,SSS_TOME9_REQ_098,SSS_TOME9_REQ_019	retries=3

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal

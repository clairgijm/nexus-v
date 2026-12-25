*** Settings ***
Documentation	@title: Fiche Robot du test SYS_IHM_TOME7_002
...	@author: J. Martin
...	@writingStatus: relu
...	@comment: dépend du simulateur
...	@requirements: SSS_TOME7_REQ_107, SSS_TOME7_REQ_081, SSS_TOME7_REQ_076, SSS_TOME7_REQ_013,
...	SSS_TOME7_REQ_006, SSS_TOME7_REQ_011, SSS_TOME7_REQ_061, SSS_TOME7_REQ_086,
...	SSS_TOME7_REQ_026, SSS_TOME7_REQ_001, SSS_TOME7_REQ_093, ${exigences_cas_4},
...	SSS_TOME7_REQ_047, SSS_TOME7_REQ_077, SSS_TOME7_REQ_024, SSS_TOME7_REQ_117
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	200 ms
${exigences_cas_4}	SSS_TOME7_REQ_117, SSS_TOME7_REQ_063, SSS_TOME7_REQ_050

*** Test Cases ***
Couper puis rétablir la liaison 1
	Rejouer la séquence opérateur	${DELAI}	requirements=SSS_TOME7_REQ_107, SSS_TOME7_REQ_081, SSS_TOME7_REQ_076, SSS_TOME7_REQ_013	timeout=30

Couper puis rétablir la liaison 2
	Couper puis rétablir la liaison	${DELAI}
	...	requirements=SSS_TOME7_REQ_006, SSS_TOME7_REQ_011, SSS_TOME7_REQ_061, SSS_TOME7_REQ_086

Couper puis rétablir la liaison 3
	Lancer le scénario nominal	requirements=SSS_TOME7_REQ_026, SSS_TOME7_REQ_001, SSS_TOME7_REQ_093, SSS_TOME7_REQ_006, SSS_TOME7_REQ_081
	Rejouer la séquence opérateur

Contrôler les journaux 4
	Couper puis rétablir la liaison	${DELAI}	requirements=${exigences_cas_4}, SSS_TOME7_REQ_076, SSS_TOME7_REQ_107	retries=3

Vérifier l'affichage de l'IHM 5
	Provoquer le cas dégradé
	Provoquer le cas dégradé	${DELAI}	requirements=SSS_TOME7_REQ_047,SSS_TOME7_REQ_077,SSS_TOME7_REQ_024,SSS_TOME7_REQ_117

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal

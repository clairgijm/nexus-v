*** Settings ***
Documentation	@title: Fiche Robot du test SYS_IHM_TOME8_001
...	@author: M. Moreau
...	@writingStatus: validé
...	@comment: dépend du simulateur
...	@requirements: SSS_TOME8_REQ_014, SSS_TOME8_REQ_002, SSS_TOME8_REQ_112, SSS_TOME8_REQ_044,
...	SSS_TOME8_REQ_013, SSS_TOME8_REQ_063, ${exigences_cas_3}, SSS_TOME8_REQ_131,
...	SSS_TOME8_REQ_094, SSS_TOME8_REQ_084, SSS_TOME8_REQ_096, SSS_TOME8_REQ_119,
...	SSS_TOME8_REQ_102
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	500 ms
${exigences_cas_2}	SSS_TOME8_REQ_044,SSS_TOME8_REQ_013
${exigences_cas_3}	SSS_TOME8_REQ_071, SSS_TOME8_REQ_066, SSS_TOME8_REQ_059, SSS_TOME8_REQ_063

*** Test Cases ***
Couper puis rétablir la liaison 1
	Rejouer la séquence opérateur
	Provoquer le cas dégradé	${DELAI}
	...	requirements=SSS_TOME8_REQ_014, SSS_TOME8_REQ_002, SSS_TOME8_REQ_112

Vérifier l'affichage de l'IHM 2
	Couper puis rétablir la liaison	requirements=${exigences_cas_2}, SSS_TOME8_REQ_063
	Vérifier l'affichage de l'IHM	${DELAI}

Contrôler les journaux 3
	Vérifier l'affichage de l'IHM	${DELAI}	requirements=${exigences_cas_3}
	Rejouer la séquence opérateur

Couper puis rétablir la liaison 4
	Lancer le scénario nominal	${DELAI}
	Lancer le scénario nominal	requirements=SSS_TOME8_REQ_131, SSS_TOME8_REQ_094, SSS_TOME8_REQ_084, SSS_TOME8_REQ_013, SSS_TOME8_REQ_096	timeout=30

Contrôler les journaux 5
	Provoquer le cas dégradé	requirements=SSS_TOME8_REQ_119, SSS_TOME8_REQ_102, SSS_TOME8_REQ_096, SSS_TOME8_REQ_112	retries=3
	Contrôler les journaux	${DELAI}
	Provoquer le cas dégradé

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal

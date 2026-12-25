*** Settings ***
Documentation	@title: Fiche Robot du test SYS_IHM_TOME8_001
...	@requirements: SSS_TOME8_REQ_066, SSS_TOME8_REQ_071, SSS_TOME8_REQ_002, SSS_TOME8_REQ_102,
...	SSS_TOME8_REQ_084, SSS_TOME8_REQ_013, SSS_TOME8_REQ_059, SSS_TOME8_REQ_119,
...	SSS_TOME8_REQ_014, SSS_TOME8_REQ_112, ${exigences_cas_11}, SSS_TOME8_REQ_063,
...	SSS_TOME8_REQ_131, ${exigences_cas_14}
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	500 ms
${exigences_cas_11}	SSS_TOME8_REQ_094
${exigences_cas_14}	SSS_TOME8_REQ_096,SSS_TOME8_REQ_102,SSS_TOME8_REQ_094

*** Test Cases ***
Provoquer le cas dégradé 1
	Couper puis rétablir la liaison	requirements=SSS_TOME8_REQ_066
	Provoquer le cas dégradé
	Contrôler les journaux

Rejouer la séquence opérateur 2
	Couper puis rétablir la liaison	${DELAI}	requirements=SSS_TOME8_REQ_071

Vérifier l'affichage de l'IHM 3
	Lancer le scénario nominal
	Lancer le scénario nominal	requirements=SSS_TOME8_REQ_002

Lancer le scénario nominal 4
	Couper puis rétablir la liaison	requirements=SSS_TOME8_REQ_102, SSS_TOME8_REQ_084	retries=3
	Rejouer la séquence opérateur
	Lancer le scénario nominal

Vérifier l'affichage de l'IHM 5
	Couper puis rétablir la liaison	${DELAI}
	Couper puis rétablir la liaison	requirements=SSS_TOME8_REQ_013
	Vérifier l'affichage de l'IHM

Couper puis rétablir la liaison 6
	Provoquer le cas dégradé
	Provoquer le cas dégradé	${DELAI}	requirements=SSS_TOME8_REQ_059	retries=3
	Couper puis rétablir la liaison

Vérifier l'affichage de l'IHM 7
	Vérifier l'affichage de l'IHM
	...	requirements=SSS_TOME8_REQ_084

Vérifier l'affichage de l'IHM 8
	Contrôler les journaux	requirements=SSS_TOME8_REQ_119
	Contrôler les journaux	${DELAI}

Couper puis rétablir la liaison 9
	Provoquer le cas dégradé	${DELAI}
	...	requirements=SSS_TOME8_REQ_014	timeout=30
	Provoquer le cas dégradé
	Provoquer le cas dégradé

Couper puis rétablir la liaison 10
	Couper puis rétablir la liaison	requirements=SSS_TOME8_REQ_112	timeout=30
	Provoquer le cas dégradé

Provoquer le cas dégradé 11
	Contrôler les journaux
	...	requirements=${exigences_cas_11},SSS_TOME8_REQ_002	timeout=30
	Couper puis rétablir la liaison	${DELAI}
	Contrôler les journaux	${DELAI}

Vérifier l'affichage de l'IHM 12
	Couper puis rétablir la liaison	requirements=SSS_TOME8_REQ_063	timeout=30
	Rejouer la séquence opérateur

Provoquer le cas dégradé 13
	Couper puis rétablir la liaison
	Provoquer le cas dégradé	${DELAI}	requirements=SSS_TOME8_REQ_131

Couper puis rétablir la liaison 14
	Couper puis rétablir la liaison
	...	requirements=${exigences_cas_14}
	Provoquer le cas dégradé
	Contrôler les journaux

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal

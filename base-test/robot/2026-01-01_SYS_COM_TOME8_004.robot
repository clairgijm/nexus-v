*** Settings ***
Documentation	@title: Fiche Robot du test SYS_COM_TOME8_004
...	@author: J. Martin
...	@writingStatus: en cours
...	@comment: à rejouer après chaque livraison
...	@requirements: ${exigences_cas_1}, SSS_TOME8_REQ_020, SSS_TOME8_REQ_130, SSS_TOME8_REQ_065,
...	SSS_TOME8_REQ_022, SSS_TOME8_REQ_064, SSS_TOME8_REQ_033, ${exigences_cas_6},
...	SSS_TOME8_REQ_071, SSS_TOME8_REQ_050, SSS_TOME8_REQ_111, SSS_TOME8_REQ_090,
...	SSS_TOME8_REQ_101, ${exigences_cas_14}, ${exigences_cas_15}, ${exigences_cas_16},
...	SSS_TOME8_REQ_089
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	200 ms
${exigences_cas_1}	SSS_TOME8_REQ_038
${exigences_cas_4}	SSS_TOME8_REQ_022
${exigences_cas_6}	SSS_TOME8_REQ_035
${base_cas_11}	SSS_TOME8_REQ_101
${exigences_cas_11}	${base_cas_11}
${exigences_cas_12}	SSS_TOME8_REQ_050
${base_cas_14}	SSS_TOME8_REQ_060
${exigences_cas_14}	${base_cas_14}
${exigences_cas_15}	SSS_TOME8_REQ_014
${exigences_cas_16}	SSS_TOME8_REQ_001

*** Test Cases ***
Couper puis rétablir la liaison 1
	Rejouer la séquence opérateur	${DELAI}
	...	requirements=${exigences_cas_1}	retries=3
	Rejouer la séquence opérateur	${DELAI}
	Vérifier l'affichage de l'IHM	${DELAI}

Lancer le scénario nominal 2
	Contrôler les journaux
	Rejouer la séquence opérateur
	...	requirements=SSS_TOME8_REQ_020

Rejouer la séquence opérateur 3
	Couper puis rétablir la liaison	requirements=SSS_TOME8_REQ_130,SSS_TOME8_REQ_065

Vérifier l'affichage de l'IHM 4
	Provoquer le cas dégradé
	Contrôler les journaux
	Vérifier l'affichage de l'IHM	requirements=${exigences_cas_4}	retries=3

Lancer le scénario nominal 5
	Provoquer le cas dégradé
	...	requirements=SSS_TOME8_REQ_064,SSS_TOME8_REQ_033
	Couper puis rétablir la liaison

Provoquer le cas dégradé 6
	Couper puis rétablir la liaison
	Vérifier l'affichage de l'IHM
	Vérifier l'affichage de l'IHM
	...	requirements=${exigences_cas_6}

Lancer le scénario nominal 7
	Lancer le scénario nominal	requirements=SSS_TOME8_REQ_071, SSS_TOME8_REQ_050

Vérifier l'affichage de l'IHM 8
	Contrôler les journaux
	Provoquer le cas dégradé	requirements=SSS_TOME8_REQ_111
	Vérifier l'affichage de l'IHM

Provoquer le cas dégradé 9
	Provoquer le cas dégradé	${DELAI}
	Rejouer la séquence opérateur	${DELAI}
	Provoquer le cas dégradé	requirements=SSS_TOME8_REQ_090

Contrôler les journaux 10
	Vérifier l'affichage de l'IHM	${DELAI}
	...	requirements=SSS_TOME8_REQ_065
	Provoquer le cas dégradé	${DELAI}

Contrôler les journaux 11
	Lancer le scénario nominal	${DELAI}	requirements=${exigences_cas_11}, SSS_TOME8_REQ_071
	Rejouer la séquence opérateur	${DELAI}

Provoquer le cas dégradé 12
	Couper puis rétablir la liaison	requirements=${exigences_cas_12}

Rejouer la séquence opérateur 13
	Provoquer le cas dégradé	${DELAI}
	Rejouer la séquence opérateur
	Couper puis rétablir la liaison
	...	requirements=SSS_TOME8_REQ_033

Lancer le scénario nominal 14
	Couper puis rétablir la liaison	${DELAI}
	Lancer le scénario nominal	requirements=${exigences_cas_14}	timeout=30
	Vérifier l'affichage de l'IHM

Contrôler les journaux 15
	Lancer le scénario nominal
	Vérifier l'affichage de l'IHM
	Couper puis rétablir la liaison
	...	requirements=${exigences_cas_15}

Contrôler les journaux 16
	Contrôler les journaux	${DELAI}	requirements=${exigences_cas_16}	retries=3

Couper puis rétablir la liaison 17
	Provoquer le cas dégradé	${DELAI}
	Provoquer le cas dégradé	requirements=SSS_TOME8_REQ_089,SSS_TOME8_REQ_064
	Contrôler les journaux

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal

*** Settings ***
Documentation	@title: Fiche Robot du test SYS_IHM_TOME1_004
...	@author: L. Petit
...	@writingStatus: validé
...	@comment: à rejouer après chaque livraison
...	@requirements: SSS_TOME1_REQ_045, ${exigences_cas_2}, SSS_TOME1_REQ_080, SSS_TOME1_REQ_124,
...	SSS_TOME1_REQ_123, SSS_TOME1_REQ_054, SSS_TOME1_REQ_122, SSS_TOME1_REQ_089,
...	SSS_TOME1_REQ_033, SSS_TOME1_REQ_038, ${exigences_cas_10}
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	500 ms
${exigences_cas_2}	SSS_TOME1_REQ_095
${exigences_cas_3}	SSS_TOME1_REQ_080
${exigences_cas_5}	SSS_TOME1_REQ_123
${exigences_cas_8}	SSS_TOME1_REQ_089
${base_cas_9}	SSS_TOME1_REQ_033
${exigences_cas_9}	${base_cas_9}, SSS_TOME1_REQ_038
${exigences_cas_10}	SSS_TOME1_REQ_105
${exigences_cas_11}	SSS_TOME1_REQ_038

*** Test Cases ***
Couper puis rétablir la liaison 1
	Rejouer la séquence opérateur
	Lancer le scénario nominal
	...	requirements=SSS_TOME1_REQ_045	retries=3

Vérifier l'affichage de l'IHM 2
	Couper puis rétablir la liaison	${DELAI}
	Couper puis rétablir la liaison	${DELAI}
	Vérifier l'affichage de l'IHM	${DELAI}	requirements=${exigences_cas_2}	mode=nominal

Couper puis rétablir la liaison 3
	Provoquer le cas dégradé	${DELAI}	requirements=${exigences_cas_3}	timeout=30

Lancer le scénario nominal 4
	Contrôler les journaux
	Vérifier l'affichage de l'IHM
	...	requirements=SSS_TOME1_REQ_124,SSS_TOME1_REQ_123
	Vérifier l'affichage de l'IHM

Contrôler les journaux 5
	Couper puis rétablir la liaison	requirements=${exigences_cas_5}
	Rejouer la séquence opérateur

Rejouer la séquence opérateur 6
	Couper puis rétablir la liaison
	Vérifier l'affichage de l'IHM	requirements=SSS_TOME1_REQ_054

Contrôler les journaux 7
	Contrôler les journaux
	Couper puis rétablir la liaison
	...	requirements=SSS_TOME1_REQ_122, SSS_TOME1_REQ_045	timeout=30
	Rejouer la séquence opérateur

Vérifier l'affichage de l'IHM 8
	Contrôler les journaux
	...	requirements=${exigences_cas_8}

Lancer le scénario nominal 9
	Provoquer le cas dégradé
	...	requirements=${exigences_cas_9}	retries=3

Lancer le scénario nominal 10
	Contrôler les journaux
	...	requirements=${exigences_cas_10}

Lancer le scénario nominal 11
	Lancer le scénario nominal	requirements=${exigences_cas_11}

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal

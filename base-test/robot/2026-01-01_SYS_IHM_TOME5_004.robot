*** Settings ***
Documentation	@title: Fiche Robot du test SYS_IHM_TOME5_004
...	@author: L. Petit
...	@writingStatus: validé
...	@comment: cas limite
...	@requirements: SSS_TOME5_REQ_069, SSS_TOME5_REQ_037, SSS_TOME5_REQ_058, SSS_TOME5_REQ_034,
...	SSS_TOME5_REQ_080, SSS_TOME5_REQ_065, ${exigences_cas_4}, SSS_TOME5_REQ_001,
...	SSS_TOME5_REQ_038, SSS_TOME5_REQ_055, SSS_TOME5_REQ_014, SSS_TOME5_REQ_033,
...	SSS_TOME5_REQ_138, SSS_TOME5_REQ_081, ${exigences_cas_11}, SSS_TOME5_REQ_110,
...	SSS_TOME5_REQ_009, SSS_TOME5_REQ_043
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	200 ms
${exigences_cas_4}	SSS_TOME5_REQ_065
${exigences_cas_6}	SSS_TOME5_REQ_038
${exigences_cas_11}	SSS_TOME5_REQ_138
${exigences_cas_14}	SSS_TOME5_REQ_043

*** Test Cases ***
Contrôler les journaux 1
	Rejouer la séquence opérateur
	Couper puis rétablir la liaison
	Vérifier l'affichage de l'IHM	requirements=SSS_TOME5_REQ_069, SSS_TOME5_REQ_037

Lancer le scénario nominal 2
	Lancer le scénario nominal	${DELAI}
	...	requirements=SSS_TOME5_REQ_058, SSS_TOME5_REQ_034	timeout=30

Lancer le scénario nominal 3
	Vérifier l'affichage de l'IHM
	...	requirements=SSS_TOME5_REQ_080, SSS_TOME5_REQ_065
	Couper puis rétablir la liaison
	Couper puis rétablir la liaison

Vérifier l'affichage de l'IHM 4
	Contrôler les journaux	requirements=${exigences_cas_4}

Lancer le scénario nominal 5
	Lancer le scénario nominal	requirements=SSS_TOME5_REQ_001
	Couper puis rétablir la liaison

Contrôler les journaux 6
	Provoquer le cas dégradé	requirements=${exigences_cas_6}	mode=nominal

Lancer le scénario nominal 7
	Provoquer le cas dégradé	requirements=SSS_TOME5_REQ_055

Vérifier l'affichage de l'IHM 8
	Lancer le scénario nominal	requirements=SSS_TOME5_REQ_014,SSS_TOME5_REQ_033
	Rejouer la séquence opérateur	${DELAI}

Provoquer le cas dégradé 9
	Provoquer le cas dégradé
	Couper puis rétablir la liaison	requirements=SSS_TOME5_REQ_033, SSS_TOME5_REQ_138	mode=nominal

Contrôler les journaux 10
	Provoquer le cas dégradé	requirements=SSS_TOME5_REQ_081

Couper puis rétablir la liaison 11
	Contrôler les journaux	requirements=${exigences_cas_11}
	Vérifier l'affichage de l'IHM

Rejouer la séquence opérateur 12
	Lancer le scénario nominal	requirements=SSS_TOME5_REQ_110, SSS_TOME5_REQ_014
	Contrôler les journaux

Couper puis rétablir la liaison 13
	Provoquer le cas dégradé
	...	requirements=SSS_TOME5_REQ_009, SSS_TOME5_REQ_034
	Contrôler les journaux	${DELAI}
	Contrôler les journaux	${DELAI}

Lancer le scénario nominal 14
	Couper puis rétablir la liaison	${DELAI}
	Contrôler les journaux	${DELAI}	requirements=${exigences_cas_14}

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal

*** Settings ***
Documentation	@title: Fiche Robot du test SYS_SECU_TOME6_001
...	@author: J. Martin
...	@writingStatus: validé
...	@requirements: SSS_TOME6_REQ_110, SSS_TOME6_REQ_004, ${exigences_cas_2}, SSS_TOME6_REQ_019,
...	SSS_TOME6_REQ_078, ${exigences_cas_5}, ${exigences_cas_6}, SSS_TOME6_REQ_077,
...	${exigences_cas_8}, ${exigences_cas_9}, ${exigences_cas_10}, ${exigences_cas_11},
...	SSS_TOME6_REQ_108, SSS_TOME6_REQ_127
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	500 ms
${base_cas_2}	SSS_TOME6_REQ_135
${exigences_cas_2}	${base_cas_2}
${exigences_cas_3}	SSS_TOME6_REQ_078
${exigences_cas_5}	SSS_TOME6_REQ_024
${exigences_cas_6}	SSS_TOME6_REQ_106
${exigences_cas_8}	SSS_TOME6_REQ_004
${exigences_cas_9}	SSS_TOME6_REQ_006
${exigences_cas_10}	SSS_TOME6_REQ_031
${exigences_cas_11}	SSS_TOME6_REQ_029,SSS_TOME6_REQ_127

*** Test Cases ***
Lancer le scénario nominal 1
	Provoquer le cas dégradé
	Contrôler les journaux	requirements=SSS_TOME6_REQ_110, SSS_TOME6_REQ_004
	Vérifier l'affichage de l'IHM

Provoquer le cas dégradé 2
	Lancer le scénario nominal	${DELAI}
	...	requirements=${exigences_cas_2},SSS_TOME6_REQ_019
	Couper puis rétablir la liaison

Lancer le scénario nominal 3
	Lancer le scénario nominal	${DELAI}	requirements=${exigences_cas_3}
	Couper puis rétablir la liaison	${DELAI}
	Lancer le scénario nominal

Rejouer la séquence opérateur 4
	Contrôler les journaux	${DELAI}
	...	requirements=SSS_TOME6_REQ_019	retries=3

Contrôler les journaux 5
	Rejouer la séquence opérateur	requirements=${exigences_cas_5}	retries=3

Contrôler les journaux 6
	Couper puis rétablir la liaison	${DELAI}	requirements=${exigences_cas_6}

Lancer le scénario nominal 7
	Lancer le scénario nominal	requirements=SSS_TOME6_REQ_077, SSS_TOME6_REQ_078

Couper puis rétablir la liaison 8
	Rejouer la séquence opérateur	requirements=${exigences_cas_8}
	Vérifier l'affichage de l'IHM
	Lancer le scénario nominal

Rejouer la séquence opérateur 9
	Rejouer la séquence opérateur	${DELAI}
	Contrôler les journaux
	Vérifier l'affichage de l'IHM	${DELAI}
	...	requirements=${exigences_cas_9}	mode=nominal

Lancer le scénario nominal 10
	Lancer le scénario nominal	requirements=${exigences_cas_10}

Rejouer la séquence opérateur 11
	Vérifier l'affichage de l'IHM	requirements=${exigences_cas_11}
	Provoquer le cas dégradé	${DELAI}

Provoquer le cas dégradé 12
	Couper puis rétablir la liaison
	Provoquer le cas dégradé
	Vérifier l'affichage de l'IHM	requirements=SSS_TOME6_REQ_108	timeout=30

Contrôler les journaux 13
	Contrôler les journaux	requirements=SSS_TOME6_REQ_127

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal

*** Settings ***
Documentation	@title: Fiche Robot du test SYS_PERF_TOME7_003
...	@author: M. Moreau
...	@writingStatus: validé
...	@requirements: SSS_TOME7_REQ_040, ${exigences_cas_2}, SSS_TOME7_REQ_068, ${exigences_cas_3},
...	SSS_TOME7_REQ_017, SSS_TOME7_REQ_103, SSS_TOME7_REQ_033, SSS_TOME7_REQ_079,
...	SSS_TOME7_REQ_051, SSS_TOME7_REQ_118, SSS_TOME7_REQ_029, SSS_TOME7_REQ_030,
...	${exigences_cas_13}, SSS_TOME7_REQ_002, ${exigences_cas_15}
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	500 ms
${exigences_cas_1}	SSS_TOME7_REQ_040
${exigences_cas_2}	SSS_TOME7_REQ_104
${exigences_cas_3}	SSS_TOME7_REQ_087
${exigences_cas_6}	SSS_TOME7_REQ_079
${exigences_cas_13}	SSS_TOME7_REQ_088
${exigences_cas_15}	SSS_TOME7_REQ_028

*** Test Cases ***
Couper puis rétablir la liaison 1
	Rejouer la séquence opérateur
	...	requirements=${exigences_cas_1}	mode=nominal

Rejouer la séquence opérateur 2
	Contrôler les journaux	requirements=${exigences_cas_2},SSS_TOME7_REQ_068
	Vérifier l'affichage de l'IHM	${DELAI}

Contrôler les journaux 3
	Rejouer la séquence opérateur	${DELAI}	requirements=${exigences_cas_3}

Rejouer la séquence opérateur 4
	Contrôler les journaux	${DELAI}
	Vérifier l'affichage de l'IHM
	...	requirements=SSS_TOME7_REQ_017
	Rejouer la séquence opérateur

Lancer le scénario nominal 5
	Provoquer le cas dégradé	${DELAI}	requirements=SSS_TOME7_REQ_103, SSS_TOME7_REQ_033

Contrôler les journaux 6
	Lancer le scénario nominal
	Contrôler les journaux	requirements=${exigences_cas_6}

Contrôler les journaux 7
	Vérifier l'affichage de l'IHM	${DELAI}	requirements=SSS_TOME7_REQ_033	timeout=30
	Rejouer la séquence opérateur

Provoquer le cas dégradé 8
	Lancer le scénario nominal	requirements=SSS_TOME7_REQ_068,SSS_TOME7_REQ_103,SSS_TOME7_REQ_051
	Rejouer la séquence opérateur

Rejouer la séquence opérateur 9
	Rejouer la séquence opérateur
	Couper puis rétablir la liaison
	...	requirements=SSS_TOME7_REQ_118
	Provoquer le cas dégradé

Provoquer le cas dégradé 10
	Contrôler les journaux	requirements=SSS_TOME7_REQ_029

Lancer le scénario nominal 11
	Couper puis rétablir la liaison	${DELAI}
	Provoquer le cas dégradé	requirements=SSS_TOME7_REQ_051
	Rejouer la séquence opérateur

Couper puis rétablir la liaison 12
	Provoquer le cas dégradé
	Contrôler les journaux	requirements=SSS_TOME7_REQ_030

Vérifier l'affichage de l'IHM 13
	Lancer le scénario nominal
	Provoquer le cas dégradé
	Lancer le scénario nominal	${DELAI}	requirements=${exigences_cas_13}	timeout=30

Lancer le scénario nominal 14
	Couper puis rétablir la liaison	${DELAI}	requirements=SSS_TOME7_REQ_002

Vérifier l'affichage de l'IHM 15
	Rejouer la séquence opérateur
	Vérifier l'affichage de l'IHM	requirements=${exigences_cas_15}

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal

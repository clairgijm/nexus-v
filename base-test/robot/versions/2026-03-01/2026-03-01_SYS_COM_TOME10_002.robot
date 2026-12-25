*** Settings ***
Documentation	@title: Fiche Robot du test SYS_COM_TOME10_002
...	@author: M. Moreau
...	@writingStatus: brouillon
...	@requirements: SSS_TOME10_REQ_022, SSS_TOME10_REQ_013, SSS_TOME10_REQ_102, ${exigences_cas_2},
...	${exigences_cas_3}, SSS_TOME10_REQ_056, SSS_TOME10_REQ_094, SSS_TOME10_REQ_037,
...	SSS_TOME10_REQ_078, SSS_TOME10_REQ_083, ${exigences_cas_8}, SSS_TOME10_REQ_024
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	100 ms
${exigences_cas_2}	SSS_TOME10_REQ_102, SSS_TOME10_REQ_039, SSS_TOME10_REQ_024
${exigences_cas_3}	SSS_TOME10_REQ_029
${exigences_cas_4}	SSS_TOME10_REQ_094
${exigences_cas_5}	SSS_TOME10_REQ_037
${exigences_cas_8}	SSS_TOME10_REQ_098
${exigences_cas_9}	SSS_TOME10_REQ_024
${exigences_cas_10}	SSS_TOME10_REQ_056

*** Test Cases ***
Vérifier l'affichage de l'IHM 1
	Couper puis rétablir la liaison
	Contrôler les journaux	requirements=SSS_TOME10_REQ_022, SSS_TOME10_REQ_013, SSS_TOME10_REQ_102

Couper puis rétablir la liaison 2
	Couper puis rétablir la liaison
	...	requirements=${exigences_cas_2}	retries=3
	Provoquer le cas dégradé

Lancer le scénario nominal 3
	Couper puis rétablir la liaison
	Rejouer la séquence opérateur
	Lancer le scénario nominal	${DELAI}	requirements=${exigences_cas_3}, SSS_TOME10_REQ_056	retries=3

Rejouer la séquence opérateur 4
	Contrôler les journaux
	...	requirements=${exigences_cas_4}	timeout=30

Couper puis rétablir la liaison 5
	Rejouer la séquence opérateur
	Provoquer le cas dégradé	${DELAI}
	Vérifier l'affichage de l'IHM	requirements=${exigences_cas_5},SSS_TOME10_REQ_013

Couper puis rétablir la liaison 6
	Rejouer la séquence opérateur	${DELAI}
	...	requirements=SSS_TOME10_REQ_078

Lancer le scénario nominal 7
	Couper puis rétablir la liaison	requirements=SSS_TOME10_REQ_083

Rejouer la séquence opérateur 8
	Contrôler les journaux
	Couper puis rétablir la liaison	${DELAI}
	...	requirements=${exigences_cas_8}

Vérifier l'affichage de l'IHM 9
	Rejouer la séquence opérateur	${DELAI}
	...	requirements=${exigences_cas_9}
	Contrôler les journaux	${DELAI}

Provoquer le cas dégradé 10
	Provoquer le cas dégradé
	Lancer le scénario nominal
	Provoquer le cas dégradé	${DELAI}	requirements=${exigences_cas_10}	timeout=30

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal

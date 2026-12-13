*** Settings ***
Documentation	Fiche Robot du test SYS_SECU_FCT5_002.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	500 ms
${exigences_cas_4}	SSS_FCT5_REQ_022 SSS_FCT5_REQ_037
${exigences_cas_5}	SSS_FCT5_REQ_078

*** Test Cases ***
Lancer le scénario nominal 1
	Documentation	@requirements: SSS_FCT5_REQ_099
	Couper puis rétablir la liaison	${DELAI}

Rejouer la séquence opérateur 2
	Documentation	@requirements: SSS_FCT5_REQ_019
	...	@author: C. Bernard
	...	@writingStatus: brouillon
	Lancer le scénario nominal
	Provoquer le cas dégradé
	Couper puis rétablir la liaison

Provoquer le cas dégradé 3
	Documentation	@author: C. Bernard
	...	@requirements: SSS_FCT5_REQ_065
	...	@writingStatus: relu
	Couper puis rétablir la liaison

Rejouer la séquence opérateur 4
	Documentation	@requirements: ${exigences_cas_4}
	...	@author: L. Petit
	...	@writingStatus: en cours
	...	@comment: cas limite
	Lancer le scénario nominal	${DELAI}
	Lancer le scénario nominal
	Couper puis rétablir la liaison

Provoquer le cas dégradé 5
	Documentation	@requirements: ${exigences_cas_5}
	...	@author: P. Durand
	...	@writingStatus: en cours
	Couper puis rétablir la liaison

Lancer le scénario nominal 6
	Documentation	@requirements: SSS_FCT5_REQ_137
	Couper puis rétablir la liaison
	Provoquer le cas dégradé

Couper puis rétablir la liaison 7
	Documentation	@author: L. Petit
	...	@writingStatus: brouillon
	...	@requirements: SSS_FCT5_REQ_084
	Contrôler les journaux	${DELAI}
	Vérifier l'affichage de l'IHM

Provoquer le cas dégradé 8
	Documentation	@author: P. Durand
	...	@writingStatus: en cours
	...	@requirements: SSS_FCT5_REQ_128
	Vérifier l'affichage de l'IHM
	Couper puis rétablir la liaison	${DELAI}

Couper puis rétablir la liaison 9
	Documentation	@requirements: SSS_FCT5_REQ_044 SSS_FCT5_REQ_065
	...	@author: C. Bernard
	...	@writingStatus: relu
	Contrôler les journaux
	Rejouer la séquence opérateur
	Vérifier l'affichage de l'IHM

Contrôler les journaux 10
	Documentation	@requirements: SSS_FCT5_REQ_116 SSS_FCT5_REQ_019
	...	@author: P. Durand
	...	@writingStatus: validé
	...	@comment: cas limite
	Couper puis rétablir la liaison	${DELAI}

Provoquer le cas dégradé 11
	Documentation	@author: C. Bernard
	...	@requirements: SSS_FCT5_REQ_067 SSS_FCT5_REQ_137
	...	@writingStatus: validé
	Provoquer le cas dégradé
	Contrôler les journaux	${DELAI}
	Rejouer la séquence opérateur	${DELAI}

Lancer le scénario nominal 12
	Documentation	@author: M. Moreau
	...	@writingStatus: relu
	...	@requirements: SSS_FCT5_REQ_060
	Vérifier l'affichage de l'IHM	${DELAI}
	Couper puis rétablir la liaison	${DELAI}
	Contrôler les journaux	${DELAI}

Contrôler les journaux 13
	Documentation	@requirements: SSS_FCT5_REQ_016
	...	@author: P. Durand
	...	@writingStatus: validé
	...	@comment: dépend du simulateur
	Rejouer la séquence opérateur
	Rejouer la séquence opérateur
	Provoquer le cas dégradé

Lancer le scénario nominal 14
	Documentation	@requirements: SSS_FCT5_REQ_037
	...	@author: P. Durand
	...	@writingStatus: validé
	...	@comment: dépend du simulateur
	Provoquer le cas dégradé
	Lancer le scénario nominal	${DELAI}
	Couper puis rétablir la liaison	${DELAI}

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal

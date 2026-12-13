*** Settings ***
Documentation	Fiche Robot du test SYS_COM_FCT4_004.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	200 ms
${exigences_cas_2}	SSS_FCT4_REQ_028
${base_cas_10}	SSS_FCT4_REQ_102
${exigences_cas_10}	${base_cas_10}

*** Test Cases ***
Couper puis rétablir la liaison 1
	Documentation	@requirements: SSS_FCT4_REQ_060 SSS_FCT4_REQ_090 SSS_FCT4_REQ_051
	Rejouer la séquence opérateur	${DELAI}

Rejouer la séquence opérateur 2
	Documentation	@requirements: ${exigences_cas_2}
	...	@author: M. Moreau
	...	@writingStatus: brouillon
	Couper puis rétablir la liaison

Rejouer la séquence opérateur 3
	Documentation	@requirements: SSS_FCT4_REQ_118
	Rejouer la séquence opérateur

Vérifier l'affichage de l'IHM 4
	Documentation	@author: L. Petit
	...	@writingStatus: relu
	...	@requirements: SSS_FCT4_REQ_098
	...	@comment: cas limite
	Lancer le scénario nominal	${DELAI}
	Vérifier l'affichage de l'IHM
	Contrôler les journaux

Lancer le scénario nominal 5
	Documentation	@requirements: SSS_FCT4_REQ_033
	Rejouer la séquence opérateur
	Lancer le scénario nominal	${DELAI}
	Vérifier l'affichage de l'IHM	${DELAI}

Couper puis rétablir la liaison 6
	Documentation	@requirements: SSS_FCT4_REQ_075
	...	@author: L. Petit
	...	@writingStatus: relu
	Provoquer le cas dégradé	${DELAI}

Rejouer la séquence opérateur 7
	Documentation	@author: C. Bernard
	...	@requirements: SSS_FCT4_REQ_133 SSS_FCT4_REQ_098
	...	@writingStatus: brouillon
	Provoquer le cas dégradé	${DELAI}
	Contrôler les journaux

Contrôler les journaux 8
	Documentation	@requirements: SSS_FCT4_REQ_051
	...	@author: M. Moreau
	...	@writingStatus: brouillon
	...	@comment: cas limite
	Lancer le scénario nominal
	Couper puis rétablir la liaison
	Lancer le scénario nominal

Lancer le scénario nominal 9
	Documentation	@requirements: SSS_FCT4_REQ_114 SSS_FCT4_REQ_033
	Rejouer la séquence opérateur
	Provoquer le cas dégradé

Couper puis rétablir la liaison 10
	Documentation	@requirements: ${exigences_cas_10}
	Lancer le scénario nominal
	Provoquer le cas dégradé
	Lancer le scénario nominal

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal

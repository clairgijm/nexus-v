*** Settings ***
Documentation	Fiche Robot du test SYS_PERF_FCT8_002.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	100 ms
${base_cas_2}	SSS_FCT8_REQ_109
${exigences_cas_2}	${base_cas_2}
${exigences_cas_8}	SSS_FCT8_REQ_017

*** Test Cases ***
Vérifier l'affichage de l'IHM 1
	Documentation	@requirements: SSS_FCT8_REQ_040
	Rejouer la séquence opérateur
	Couper puis rétablir la liaison

Couper puis rétablir la liaison 2
	Documentation	@author: L. Petit
	...	@writingStatus: relu
	...	@requirements: ${exigences_cas_2} SSS_FCT8_REQ_088
	Lancer le scénario nominal
	Rejouer la séquence opérateur
	Provoquer le cas dégradé	${DELAI}

Couper puis rétablir la liaison 3
	Documentation	@author: P. Durand
	...	@writingStatus: en cours
	...	@comment: repris de la campagne V1
	...	@requirements: SSS_FCT8_REQ_023
	Contrôler les journaux	${DELAI}
	Lancer le scénario nominal	${DELAI}

Contrôler les journaux 4
	Documentation	@author: J. Martin
	...	@requirements: SSS_FCT8_REQ_037
	...	@writingStatus: brouillon
	Vérifier l'affichage de l'IHM	${DELAI}
	Provoquer le cas dégradé
	Lancer le scénario nominal	${DELAI}

Lancer le scénario nominal 5
	Documentation	@author: C. Bernard
	...	@requirements: SSS_FCT8_REQ_088
	...	@writingStatus: brouillon
	...	@comment: dépend du simulateur
	Contrôler les journaux	${DELAI}

Lancer le scénario nominal 6
	Documentation	@requirements: SSS_FCT8_REQ_045 SSS_FCT8_REQ_040
	...	@author: M. Moreau
	...	@writingStatus: relu
	Couper puis rétablir la liaison	${DELAI}
	Vérifier l'affichage de l'IHM
	Provoquer le cas dégradé

Rejouer la séquence opérateur 7
	Documentation	@author: L. Petit
	...	@requirements: SSS_FCT8_REQ_095
	...	@writingStatus: brouillon
	...	@comment: repris de la campagne V1
	Couper puis rétablir la liaison
	Lancer le scénario nominal

Couper puis rétablir la liaison 8
	Documentation	@requirements: ${exigences_cas_8}
	...	@author: P. Durand
	...	@writingStatus: validé
	Provoquer le cas dégradé	${DELAI}
	Rejouer la séquence opérateur

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal

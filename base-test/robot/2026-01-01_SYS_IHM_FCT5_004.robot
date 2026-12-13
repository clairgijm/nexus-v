*** Settings ***
Documentation	Fiche Robot du test SYS_IHM_FCT5_004.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	200 ms
${exigences_cas_1}	SSS_FCT5_REQ_099,SSS_FCT5_REQ_109,SSS_FCT5_REQ_052
${exigences_cas_3}	SSS_FCT5_REQ_073
${base_cas_4}	SSS_FCT5_REQ_037
${exigences_cas_4}	${base_cas_4}

*** Test Cases ***
Contrôler les journaux 1
	Documentation	@author: L. Petit
	...	@writingStatus: brouillon
	...	@requirements: ${exigences_cas_1}
	...	@comment: cas limite
	Lancer le scénario nominal
	Couper puis rétablir la liaison

Provoquer le cas dégradé 2
	Documentation	@requirements: SSS_FCT5_REQ_052 SSS_FCT5_REQ_035
	Couper puis rétablir la liaison

Rejouer la séquence opérateur 3
	Documentation	@author: M. Moreau
	...	@requirements: ${exigences_cas_3} SSS_FCT5_REQ_087
	...	@writingStatus: relu
	...	@comment: cas limite
	Couper puis rétablir la liaison
	Provoquer le cas dégradé
	Contrôler les journaux	${DELAI}

Provoquer le cas dégradé 4
	Documentation	@author: J. Martin
	...	@writingStatus: brouillon
	...	@requirements: ${exigences_cas_4}
	Couper puis rétablir la liaison	${DELAI}
	Contrôler les journaux

Vérifier l'affichage de l'IHM 5
	Documentation	@author: L. Petit
	...	@requirements: SSS_FCT5_REQ_041
	...	@writingStatus: en cours
	...	@comment: dépend du simulateur
	Provoquer le cas dégradé	${DELAI}

Lancer le scénario nominal 6
	Documentation	@author: J. Martin
	...	@requirements: SSS_FCT5_REQ_089 SSS_FCT5_REQ_035
	...	@writingStatus: brouillon
	Contrôler les journaux	${DELAI}

Provoquer le cas dégradé 7
	Documentation	@author: M. Moreau
	...	@requirements: SSS_FCT5_REQ_115 SSS_FCT5_REQ_037
	...	@writingStatus: en cours
	Rejouer la séquence opérateur	${DELAI}
	Vérifier l'affichage de l'IHM
	Rejouer la séquence opérateur

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal

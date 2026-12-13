*** Settings ***
Documentation	Fiche Robot du test SYS_COM_FCT7_001.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	200 ms
${exigences_cas_2}	SSS_FCT7_REQ_018,SSS_FCT7_REQ_030,SSS_FCT7_REQ_034
${base_cas_4}	SSS_FCT7_REQ_030
${exigences_cas_4}	${base_cas_4}
${exigences_cas_10}	SSS_FCT7_REQ_069, SSS_FCT7_REQ_094
${exigences_cas_11}	SSS_FCT7_REQ_094

*** Test Cases ***
Provoquer le cas dégradé 1
	Documentation	@author: M. Moreau
	...	@requirements: SSS_FCT7_REQ_133
	...	@writingStatus: relu
	Lancer le scénario nominal

Lancer le scénario nominal 2
	Documentation	@author: J. Martin
	...	@writingStatus: brouillon
	...	@comment: cas limite
	...	@requirements: ${exigences_cas_2}
	Provoquer le cas dégradé
	Rejouer la séquence opérateur
	Couper puis rétablir la liaison

Lancer le scénario nominal 3
	Documentation	@author: L. Petit
	...	@requirements: SSS_FCT7_REQ_097
	...	@writingStatus: en cours
	Contrôler les journaux

Couper puis rétablir la liaison 4
	Documentation	@requirements: ${exigences_cas_4}
	Vérifier l'affichage de l'IHM

Provoquer le cas dégradé 5
	Documentation	@requirements: SSS_FCT7_REQ_095 SSS_FCT7_REQ_097
	...	@author: L. Petit
	...	@writingStatus: brouillon
	Provoquer le cas dégradé	${DELAI}
	Couper puis rétablir la liaison
	Vérifier l'affichage de l'IHM

Rejouer la séquence opérateur 6
	Documentation	@author: L. Petit
	...	@writingStatus: validé
	...	@comment: dépend du simulateur
	...	@requirements: SSS_FCT7_REQ_034
	Couper puis rétablir la liaison
	Provoquer le cas dégradé
	Vérifier l'affichage de l'IHM

Rejouer la séquence opérateur 7
	Documentation	@author: P. Durand
	...	@writingStatus: brouillon
	...	@requirements: SSS_FCT7_REQ_104
	...	@comment: dépend du simulateur
	Rejouer la séquence opérateur
	Vérifier l'affichage de l'IHM

Vérifier l'affichage de l'IHM 8
	Documentation	@author: P. Durand
	...	@writingStatus: brouillon
	...	@requirements: SSS_FCT7_REQ_059
	Vérifier l'affichage de l'IHM
	Contrôler les journaux

Couper puis rétablir la liaison 9
	Documentation	@author: P. Durand
	...	@writingStatus: en cours
	...	@requirements: SSS_FCT7_REQ_102
	Lancer le scénario nominal
	Contrôler les journaux	${DELAI}
	Lancer le scénario nominal	${DELAI}

Vérifier l'affichage de l'IHM 10
	Documentation	@author: L. Petit
	...	@requirements: ${exigences_cas_10}
	...	@writingStatus: validé
	...	@comment: à rejouer après chaque livraison
	Provoquer le cas dégradé	${DELAI}

Provoquer le cas dégradé 11
	Documentation	@requirements: ${exigences_cas_11}
	Contrôler les journaux	${DELAI}
	Contrôler les journaux	${DELAI}

Provoquer le cas dégradé 12
	Documentation	@requirements: SSS_FCT7_REQ_026
	Rejouer la séquence opérateur	${DELAI}
	Lancer le scénario nominal

Lancer le scénario nominal 13
	Documentation	@author: J. Martin
	...	@requirements: SSS_FCT7_REQ_078
	...	@writingStatus: validé
	...	@comment: cas limite
	Provoquer le cas dégradé

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal

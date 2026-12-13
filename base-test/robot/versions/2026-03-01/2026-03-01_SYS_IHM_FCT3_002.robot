*** Settings ***
Documentation	Fiche Robot du test SYS_IHM_FCT3_002.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	100 ms
${exigences_cas_1}	SSS_FCT3_REQ_129 SSS_FCT3_REQ_145 SSS_FCT3_REQ_076
${exigences_cas_6}	SSS_FCT3_REQ_123 SSS_FCT3_REQ_106

*** Test Cases ***
Provoquer le cas dégradé 1
	Documentation	@author: J. Martin
	...	@writingStatus: brouillon
	...	@requirements: ${exigences_cas_1} SSS_FCT3_REQ_090 SSS_FCT3_REQ_069 SSS_FCT3_REQ_026
	Provoquer le cas dégradé
	Lancer le scénario nominal

Contrôler les journaux 2
	Documentation	@author: L. Petit
	...	@writingStatus: brouillon
	...	@requirements: SSS_FCT3_REQ_072 SSS_FCT3_REQ_116 SSS_FCT3_REQ_118 SSS_FCT3_REQ_032
	...	@comment: repris de la campagne V1
	Vérifier l'affichage de l'IHM
	Vérifier l'affichage de l'IHM	${DELAI}

Lancer le scénario nominal 3
	Documentation	@author: J. Martin
	...	@writingStatus: validé
	...	@requirements: SSS_FCT3_REQ_018 SSS_FCT3_REQ_034 SSS_FCT3_REQ_075
	...	@comment: dépend du simulateur
	Rejouer la séquence opérateur	${DELAI}
	Vérifier l'affichage de l'IHM

Lancer le scénario nominal 4
	Documentation	@author: J. Martin
	...	@writingStatus: en cours
	...	@requirements: SSS_FCT3_REQ_133 SSS_FCT3_REQ_065 SSS_FCT3_REQ_001 SSS_FCT3_REQ_129 SSS_FCT3_REQ_106 SSS_FCT3_REQ_024
	...	@comment: cas limite
	Lancer le scénario nominal
	Couper puis rétablir la liaison
	Lancer le scénario nominal

Rejouer la séquence opérateur 5
	Documentation	@author: C. Bernard
	...	@writingStatus: relu
	...	@comment: à rejouer après chaque livraison
	...	@requirements: SSS_FCT3_REQ_069 SSS_FCT3_REQ_039 SSS_FCT3_REQ_026
	Vérifier l'affichage de l'IHM	${DELAI}

Rejouer la séquence opérateur 6
	Documentation	@author: J. Martin
	...	@writingStatus: en cours
	...	@requirements: ${exigences_cas_6} SSS_FCT3_REQ_024 SSS_FCT3_REQ_065
	Provoquer le cas dégradé
	Rejouer la séquence opérateur	${DELAI}
	Contrôler les journaux

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal

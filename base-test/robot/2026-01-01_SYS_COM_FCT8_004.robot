*** Settings ***
Documentation	Fiche Robot du test SYS_COM_FCT8_004.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	100 ms
${exigences_cas_4}	SSS_FCT8_REQ_091, SSS_FCT8_REQ_030

*** Test Cases ***
Provoquer le cas dégradé 1
	Documentation	@author: M. Moreau
	...	@writingStatus: relu
	...	@requirements: SSS_FCT8_REQ_098 SSS_FCT8_REQ_033 SSS_FCT8_REQ_101
	...	@comment: à rejouer après chaque livraison
	Provoquer le cas dégradé	${DELAI}

Contrôler les journaux 2
	Documentation	@author: J. Martin
	...	@requirements: SSS_FCT8_REQ_074 SSS_FCT8_REQ_084 SSS_FCT8_REQ_033
	...	@writingStatus: relu
	...	@comment: à rejouer après chaque livraison
	Vérifier l'affichage de l'IHM

Rejouer la séquence opérateur 3
	Documentation	@author: P. Durand
	...	@requirements: SSS_FCT8_REQ_019 SSS_FCT8_REQ_068 SSS_FCT8_REQ_091 SSS_FCT8_REQ_079
	...	@writingStatus: validé
	...	@comment: dépend du simulateur
	Lancer le scénario nominal
	Lancer le scénario nominal

Provoquer le cas dégradé 4
	Documentation	@author: L. Petit
	...	@requirements: ${exigences_cas_4} SSS_FCT8_REQ_074
	...	@writingStatus: relu
	Provoquer le cas dégradé
	Rejouer la séquence opérateur

Couper puis rétablir la liaison 5
	Documentation	@author: L. Petit
	...	@requirements: SSS_FCT8_REQ_079 SSS_FCT8_REQ_010
	...	@writingStatus: validé
	...	@comment: cas limite
	Couper puis rétablir la liaison

Vérifier l'affichage de l'IHM 6
	Documentation	@requirements: SSS_FCT8_REQ_099 SSS_FCT8_REQ_089
	Vérifier l'affichage de l'IHM	${DELAI}
	Vérifier l'affichage de l'IHM	${DELAI}

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal

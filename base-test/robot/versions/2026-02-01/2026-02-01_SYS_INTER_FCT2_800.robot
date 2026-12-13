*** Settings ***
Documentation	Fiche Robot du test SYS_INTER_FCT2_800.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	500 ms
${exigences_cas_4}	SSS_FCT3_REQ_055
${exigences_cas_6}	SSS_FCT2_REQ_059

*** Test Cases ***
Lancer le scénario nominal 1
	Documentation	@author: L. Petit
	...	@requirements: SSS_FCT3_REQ_012 SSS_FCT3_REQ_049
	...	@writingStatus: validé
	Provoquer le cas dégradé

Vérifier l'affichage de l'IHM 2
	Documentation	@requirements: SSS_FCT3_REQ_049 SSS_FCT3_REQ_008
	...	@author: L. Petit
	...	@writingStatus: brouillon
	...	@comment: dépend du simulateur
	Contrôler les journaux	${DELAI}
	Lancer le scénario nominal	${DELAI}
	Couper puis rétablir la liaison

Lancer le scénario nominal 3
	Documentation	@author: L. Petit
	...	@writingStatus: en cours
	...	@requirements: SSS_FCT3_REQ_118
	...	@comment: cas limite
	Provoquer le cas dégradé

Rejouer la séquence opérateur 4
	Documentation	@requirements: ${exigences_cas_4}
	Couper puis rétablir la liaison
	Couper puis rétablir la liaison

Rejouer la séquence opérateur 5
	Documentation	@requirements: SSS_FCT3_REQ_008
	...	@author: C. Bernard
	...	@writingStatus: relu
	Vérifier l'affichage de l'IHM

Vérifier l'affichage de l'IHM 6
	Documentation	@author: L. Petit
	...	@writingStatus: en cours
	...	@comment: dépend du simulateur
	...	@requirements: ${exigences_cas_6}
	Contrôler les journaux
	Couper puis rétablir la liaison

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal

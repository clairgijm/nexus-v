*** Settings ***
Documentation	Fiche Robot du test SYS_COM_TOME10_002.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	100 ms
${exigences_cas_5}	SSS_TOME10_REQ_024
${exigences_cas_7}	SSS_TOME10_REQ_098

*** Test Cases ***
Lancer le scénario nominal 1
	Documentation	@requirements: SSS_TOME10_REQ_083
	Vérifier l'affichage de l'IHM
	Vérifier l'affichage de l'IHM	${DELAI}
	Provoquer le cas dégradé

Provoquer le cas dégradé 2
	Documentation	@author: J. Martin
	...	@writingStatus: relu
	...	@requirements: SSS_TOME10_REQ_022 SSS_TOME10_REQ_024
	...	@comment: cas limite
	Vérifier l'affichage de l'IHM	${DELAI}
	Lancer le scénario nominal

Provoquer le cas dégradé 3
	Documentation	@requirements: SSS_TOME10_REQ_029
	Lancer le scénario nominal

Contrôler les journaux 4
	Documentation	@requirements: SSS_TOME10_REQ_013
	...	@author: L. Petit
	...	@writingStatus: brouillon
	Provoquer le cas dégradé
	Lancer le scénario nominal

Provoquer le cas dégradé 5
	Documentation	@requirements: ${exigences_cas_5}
	Provoquer le cas dégradé

Vérifier l'affichage de l'IHM 6
	Documentation	@author: J. Martin
	...	@writingStatus: relu
	...	@comment: repris de la campagne V1
	...	@requirements: SSS_TOME10_REQ_056 SSS_TOME10_REQ_022
	Couper puis rétablir la liaison	${DELAI}
	Couper puis rétablir la liaison

Rejouer la séquence opérateur 7
	Documentation	@author: C. Bernard
	...	@writingStatus: en cours
	...	@requirements: ${exigences_cas_7}
	Provoquer le cas dégradé
	Lancer le scénario nominal

Provoquer le cas dégradé 8
	Documentation	@author: J. Martin
	...	@writingStatus: brouillon
	...	@requirements: SSS_TOME10_REQ_094 SSS_TOME10_REQ_037
	Contrôler les journaux
	Rejouer la séquence opérateur
	Couper puis rétablir la liaison

Provoquer le cas dégradé 9
	Documentation	@requirements: SSS_TOME10_REQ_039
	Rejouer la séquence opérateur
	Lancer le scénario nominal

Couper puis rétablir la liaison 10
	Documentation	@requirements: SSS_TOME10_REQ_037 SSS_TOME10_REQ_102
	...	@author: P. Durand
	...	@writingStatus: relu
	...	@comment: dépend du simulateur
	Vérifier l'affichage de l'IHM	${DELAI}
	Contrôler les journaux
	Contrôler les journaux

Contrôler les journaux 11
	Documentation	@author: M. Moreau
	...	@writingStatus: en cours
	...	@requirements: SSS_TOME10_REQ_078
	...	@comment: repris de la campagne V1
	Contrôler les journaux

Provoquer le cas dégradé 12
	Documentation	@requirements: SSS_TOME10_REQ_102
	...	@author: P. Durand
	...	@writingStatus: validé
	...	@comment: dépend du simulateur
	Contrôler les journaux	${DELAI}

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal

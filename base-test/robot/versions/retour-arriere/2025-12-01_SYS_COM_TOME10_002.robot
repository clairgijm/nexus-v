*** Settings ***
Documentation	Fiche Robot du test SYS_COM_TOME10_002.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	200 ms
${exigences_cas_5}	SSS_TOME10_REQ_022
${exigences_cas_6}	SSS_TOME10_REQ_037
${exigences_cas_8}	SSS_TOME10_REQ_094

*** Test Cases ***
Contrôler les journaux 1
	Documentation	@requirements: SSS_TOME10_REQ_013 SSS_TOME10_REQ_078
	...	@author: C. Bernard
	...	@writingStatus: validé
	...	@comment: repris de la campagne V1
	Provoquer le cas dégradé	${DELAI}
	Contrôler les journaux	${DELAI}
	Couper puis rétablir la liaison	${DELAI}

Vérifier l'affichage de l'IHM 2
	Documentation	@requirements: SSS_TOME10_REQ_056
	...	@author: L. Petit
	...	@writingStatus: brouillon
	Rejouer la séquence opérateur
	Lancer le scénario nominal

Vérifier l'affichage de l'IHM 3
	Documentation	@author: C. Bernard
	...	@requirements: SSS_TOME10_REQ_029 SSS_TOME10_REQ_037 SSS_TOME10_REQ_102
	...	@writingStatus: relu
	Vérifier l'affichage de l'IHM
	Vérifier l'affichage de l'IHM

Provoquer le cas dégradé 4
	Documentation	@author: J. Martin
	...	@requirements: SSS_TOME10_REQ_024
	...	@writingStatus: brouillon
	Vérifier l'affichage de l'IHM
	Provoquer le cas dégradé

Vérifier l'affichage de l'IHM 5
	Documentation	@requirements: ${exigences_cas_5}
	Lancer le scénario nominal
	Vérifier l'affichage de l'IHM
	Vérifier l'affichage de l'IHM

Vérifier l'affichage de l'IHM 6
	Documentation	@author: J. Martin
	...	@writingStatus: validé
	...	@requirements: ${exigences_cas_6}
	Contrôler les journaux	${DELAI}
	Vérifier l'affichage de l'IHM

Provoquer le cas dégradé 7
	Documentation	@requirements: SSS_TOME10_REQ_039 SSS_TOME10_REQ_056
	Vérifier l'affichage de l'IHM
	Rejouer la séquence opérateur	${DELAI}

Couper puis rétablir la liaison 8
	Documentation	@requirements: ${exigences_cas_8}
	Couper puis rétablir la liaison
	Contrôler les journaux

Provoquer le cas dégradé 9
	Documentation	@author: M. Moreau
	...	@requirements: SSS_TOME10_REQ_102
	...	@writingStatus: relu
	...	@comment: dépend du simulateur
	Provoquer le cas dégradé

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal

*** Settings ***
Documentation	Fiche Robot du test SYS_COM_TOME1_003.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	200 ms
${exigences_cas_3}	SSS_TOME1_REQ_093
${exigences_cas_4}	SSS_TOME1_REQ_084
${exigences_cas_10}	SSS_TOME1_REQ_011

*** Test Cases ***
Couper puis rétablir la liaison 1
	Documentation	@author: P. Durand
	...	@requirements: SSS_TOME1_REQ_062 SSS_TOME1_REQ_096
	...	@writingStatus: relu
	...	@comment: cas limite
	Couper puis rétablir la liaison	${DELAI}
	Contrôler les journaux

Provoquer le cas dégradé 2
	Documentation	@author: J. Martin
	...	@writingStatus: brouillon
	...	@requirements: SSS_TOME1_REQ_047
	Couper puis rétablir la liaison	${DELAI}

Lancer le scénario nominal 3
	Documentation	@requirements: ${exigences_cas_3}
	Contrôler les journaux

Provoquer le cas dégradé 4
	Documentation	@requirements: ${exigences_cas_4}
	Rejouer la séquence opérateur
	Contrôler les journaux

Lancer le scénario nominal 5
	Documentation	@author: M. Moreau
	...	@requirements: SSS_TOME1_REQ_109
	...	@writingStatus: en cours
	...	@comment: dépend du simulateur
	Rejouer la séquence opérateur	${DELAI}
	Couper puis rétablir la liaison
	Contrôler les journaux

Lancer le scénario nominal 6
	Documentation	@author: P. Durand
	...	@requirements: SSS_TOME1_REQ_010
	...	@writingStatus: validé
	Vérifier l'affichage de l'IHM	${DELAI}
	Contrôler les journaux

Couper puis rétablir la liaison 7
	Documentation	@requirements: SSS_TOME1_REQ_087
	...	@author: J. Martin
	...	@writingStatus: validé
	...	@comment: repris de la campagne V1
	Contrôler les journaux	${DELAI}
	Provoquer le cas dégradé
	Provoquer le cas dégradé	${DELAI}

Rejouer la séquence opérateur 8
	Documentation	@author: M. Moreau
	...	@requirements: SSS_TOME1_REQ_096 SSS_TOME1_REQ_023 SSS_TOME1_REQ_087
	...	@writingStatus: brouillon
	Contrôler les journaux	${DELAI}
	Vérifier l'affichage de l'IHM	${DELAI}

Rejouer la séquence opérateur 9
	Documentation	@author: P. Durand
	...	@writingStatus: validé
	...	@requirements: SSS_TOME1_REQ_023
	Rejouer la séquence opérateur
	Rejouer la séquence opérateur
	Rejouer la séquence opérateur

Lancer le scénario nominal 10
	Documentation	@requirements: ${exigences_cas_10}
	Contrôler les journaux
	Provoquer le cas dégradé

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal

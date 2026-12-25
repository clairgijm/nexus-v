*** Settings ***
Documentation	Fiche Robot du test SYS_COM_TOME1_003.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	500 ms
${exigences_cas_5}	SSS_TOME1_REQ_062 SSS_TOME1_REQ_011
${exigences_cas_10}	SSS_TOME1_REQ_011

*** Test Cases ***
Contrôler les journaux 1
	Documentation	@author: L. Petit
	...	@writingStatus: relu
	...	@requirements: SSS_TOME1_REQ_109 SSS_TOME1_REQ_084
	Rejouer la séquence opérateur

Rejouer la séquence opérateur 2
	Documentation	@requirements: SSS_TOME1_REQ_010
	Lancer le scénario nominal
	Rejouer la séquence opérateur

Vérifier l'affichage de l'IHM 3
	Documentation	@requirements: SSS_TOME1_REQ_093
	...	@author: L. Petit
	...	@writingStatus: brouillon
	Vérifier l'affichage de l'IHM

Couper puis rétablir la liaison 4
	Documentation	@author: L. Petit
	...	@writingStatus: brouillon
	...	@requirements: SSS_TOME1_REQ_096 SSS_TOME1_REQ_023
	Couper puis rétablir la liaison
	Vérifier l'affichage de l'IHM
	Lancer le scénario nominal	${DELAI}

Lancer le scénario nominal 5
	Documentation	@author: J. Martin
	...	@writingStatus: brouillon
	...	@requirements: ${exigences_cas_5}
	Rejouer la séquence opérateur

Provoquer le cas dégradé 6
	Documentation	@author: J. Martin
	...	@requirements: SSS_TOME1_REQ_070
	...	@writingStatus: en cours
	...	@comment: à rejouer après chaque livraison
	Vérifier l'affichage de l'IHM
	Rejouer la séquence opérateur

Contrôler les journaux 7
	Documentation	@author: M. Moreau
	...	@writingStatus: en cours
	...	@requirements: SSS_TOME1_REQ_047
	Contrôler les journaux
	Provoquer le cas dégradé

Rejouer la séquence opérateur 8
	Documentation	@requirements: SSS_TOME1_REQ_023 SSS_TOME1_REQ_047
	Contrôler les journaux
	Rejouer la séquence opérateur	${DELAI}

Couper puis rétablir la liaison 9
	Documentation	@author: L. Petit
	...	@requirements: SSS_TOME1_REQ_087
	...	@writingStatus: en cours
	Vérifier l'affichage de l'IHM

Provoquer le cas dégradé 10
	Documentation	@requirements: ${exigences_cas_10}
	Lancer le scénario nominal	${DELAI}
	Couper puis rétablir la liaison
	Vérifier l'affichage de l'IHM	${DELAI}

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal

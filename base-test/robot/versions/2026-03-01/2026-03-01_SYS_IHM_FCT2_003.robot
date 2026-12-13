*** Settings ***
Documentation	Fiche Robot du test SYS_IHM_FCT2_003.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	100 ms
${exigences_cas_7}	SSS_FCT2_REQ_025, SSS_FCT2_REQ_130

*** Test Cases ***
Couper puis rétablir la liaison 1
	Documentation	@author: J. Martin
	...	@requirements: SSS_FCT2_REQ_130 SSS_FCT2_REQ_125
	...	@writingStatus: relu
	Provoquer le cas dégradé	${DELAI}
	Lancer le scénario nominal
	Lancer le scénario nominal

Couper puis rétablir la liaison 2
	Documentation	@requirements: SSS_FCT2_REQ_005 SSS_FCT2_REQ_099
	Couper puis rétablir la liaison
	Lancer le scénario nominal

Rejouer la séquence opérateur 3
	Documentation	@author: M. Moreau
	...	@writingStatus: validé
	...	@comment: repris de la campagne V1
	...	@requirements: SSS_FCT2_REQ_027 SSS_FCT2_REQ_121 SSS_FCT2_REQ_005
	Provoquer le cas dégradé
	Rejouer la séquence opérateur

Couper puis rétablir la liaison 4
	Documentation	@author: J. Martin
	...	@requirements: SSS_FCT2_REQ_085
	...	@writingStatus: validé
	Contrôler les journaux
	Contrôler les journaux
	Contrôler les journaux

Contrôler les journaux 5
	Documentation	@requirements: SSS_FCT2_REQ_014 SSS_FCT2_REQ_099
	Lancer le scénario nominal

Rejouer la séquence opérateur 6
	Documentation	@requirements: SSS_FCT2_REQ_064
	...	@author: P. Durand
	...	@writingStatus: en cours
	Rejouer la séquence opérateur
	Rejouer la séquence opérateur
	Couper puis rétablir la liaison

Provoquer le cas dégradé 7
	Documentation	@requirements: ${exigences_cas_7}
	...	@author: C. Bernard
	...	@writingStatus: en cours
	Contrôler les journaux	${DELAI}

Contrôler les journaux 8
	Documentation	@author: C. Bernard
	...	@writingStatus: relu
	...	@requirements: SSS_FCT2_REQ_086
	Lancer le scénario nominal

Couper puis rétablir la liaison 9
	Documentation	@requirements: SSS_FCT2_REQ_062
	Couper puis rétablir la liaison	${DELAI}
	Provoquer le cas dégradé	${DELAI}

Lancer le scénario nominal 10
	Documentation	@author: J. Martin
	...	@writingStatus: brouillon
	...	@requirements: SSS_FCT2_REQ_129 SSS_FCT2_REQ_014
	Rejouer la séquence opérateur
	Vérifier l'affichage de l'IHM	${DELAI}

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal

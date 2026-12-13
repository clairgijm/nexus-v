*** Settings ***
Documentation	Fiche Robot du test SYS_PERF_FCT5_001.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	500 ms
${exigences_cas_1}	SSS_FCT5_REQ_107, SSS_FCT5_REQ_048, SSS_FCT5_REQ_127
${exigences_cas_2}	SSS_FCT5_REQ_127 SSS_FCT5_REQ_072
${exigences_cas_3}	SSS_FCT5_REQ_104
${exigences_cas_6}	SSS_FCT5_REQ_020
${exigences_cas_8}	SSS_FCT5_REQ_070

*** Test Cases ***
Contrôler les journaux 1
	Documentation	@requirements: ${exigences_cas_1}
	Couper puis rétablir la liaison
	Rejouer la séquence opérateur
	Provoquer le cas dégradé

Contrôler les journaux 2
	Documentation	@requirements: ${exigences_cas_2}
	Contrôler les journaux	${DELAI}

Contrôler les journaux 3
	Documentation	@requirements: ${exigences_cas_3} SSS_FCT5_REQ_116
	Contrôler les journaux

Vérifier l'affichage de l'IHM 4
	Documentation	@requirements: SSS_FCT5_REQ_046 SSS_FCT5_REQ_070
	...	@author: M. Moreau
	...	@writingStatus: relu
	Lancer le scénario nominal
	Vérifier l'affichage de l'IHM	${DELAI}

Vérifier l'affichage de l'IHM 5
	Documentation	@requirements: SSS_FCT5_REQ_100 SSS_FCT5_REQ_046
	Couper puis rétablir la liaison	${DELAI}
	Contrôler les journaux	${DELAI}
	Provoquer le cas dégradé

Rejouer la séquence opérateur 6
	Documentation	@author: L. Petit
	...	@requirements: ${exigences_cas_6}
	...	@writingStatus: brouillon
	...	@comment: cas limite
	Couper puis rétablir la liaison

Provoquer le cas dégradé 7
	Documentation	@requirements: SSS_FCT5_REQ_130 SSS_FCT5_REQ_107
	...	@author: J. Martin
	...	@writingStatus: validé
	...	@comment: repris de la campagne V1
	Provoquer le cas dégradé
	Lancer le scénario nominal

Vérifier l'affichage de l'IHM 8
	Documentation	@requirements: ${exigences_cas_8}
	...	@author: M. Moreau
	...	@writingStatus: validé
	Rejouer la séquence opérateur
	Lancer le scénario nominal

Rejouer la séquence opérateur 9
	Documentation	@author: J. Martin
	...	@writingStatus: brouillon
	...	@requirements: SSS_FCT5_REQ_096
	Rejouer la séquence opérateur

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal

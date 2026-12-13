*** Settings ***
Documentation	Fiche Robot du test SYS_PERF_FCT5_001.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	500 ms
${base_cas_1}	SSS_FCT5_REQ_013,SSS_FCT5_REQ_048
${exigences_cas_1}	${base_cas_1}, SSS_FCT5_REQ_070 SSS_FCT5_REQ_096 SSS_FCT5_REQ_116

*** Test Cases ***
Rejouer la séquence opérateur 1
	Documentation	@author: M. Moreau
	...	@writingStatus: validé
	...	@comment: repris de la campagne V1
	...	@requirements: ${exigences_cas_1}
	Contrôler les journaux
	Lancer le scénario nominal

Lancer le scénario nominal 2
	Documentation	@requirements: SSS_FCT5_REQ_100 SSS_FCT5_REQ_116 SSS_FCT5_REQ_107
	Provoquer le cas dégradé

Vérifier l'affichage de l'IHM 3
	Documentation	@requirements: SSS_FCT5_REQ_130 SSS_FCT5_REQ_020 SSS_FCT5_REQ_072
	Contrôler les journaux	${DELAI}
	Provoquer le cas dégradé

Provoquer le cas dégradé 4
	Documentation	@requirements: SSS_FCT5_REQ_104 SSS_FCT5_REQ_127 SSS_FCT5_REQ_046 SSS_FCT5_REQ_070 SSS_FCT5_REQ_107 SSS_FCT5_REQ_020
	...	@author: M. Moreau
	...	@writingStatus: brouillon
	Provoquer le cas dégradé
	Couper puis rétablir la liaison
	Contrôler les journaux	${DELAI}

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal

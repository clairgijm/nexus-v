*** Settings ***
Documentation	Fiche Robot du test SYS_SECU_TOME10_001.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	500 ms
${base_cas_2}	SSS_TOME10_REQ_033 SSS_TOME10_REQ_038
${exigences_cas_2}	${base_cas_2}, SSS_TOME10_REQ_041, SSS_TOME10_REQ_076
${exigences_cas_3}	SSS_TOME10_REQ_041
${exigences_cas_4}	SSS_TOME10_REQ_032
${exigences_cas_7}	SSS_TOME10_REQ_076

*** Test Cases ***
Vérifier l'affichage de l'IHM 1
	Documentation	@author: L. Petit
	...	@writingStatus: validé
	...	@requirements: SSS_TOME10_REQ_006 SSS_TOME10_REQ_109 SSS_TOME10_REQ_069
	Contrôler les journaux	${DELAI}
	Contrôler les journaux	${DELAI}

Couper puis rétablir la liaison 2
	Documentation	@author: L. Petit
	...	@writingStatus: en cours
	...	@comment: repris de la campagne V1
	...	@requirements: ${exigences_cas_2}
	Lancer le scénario nominal	${DELAI}
	Rejouer la séquence opérateur
	Lancer le scénario nominal

Vérifier l'affichage de l'IHM 3
	Documentation	@requirements: ${exigences_cas_3} SSS_TOME10_REQ_069
	Lancer le scénario nominal

Rejouer la séquence opérateur 4
	Documentation	@requirements: ${exigences_cas_4} SSS_TOME10_REQ_039
	Rejouer la séquence opérateur

Vérifier l'affichage de l'IHM 5
	Documentation	@requirements: SSS_TOME10_REQ_031
	Couper puis rétablir la liaison

Provoquer le cas dégradé 6
	Documentation	@author: J. Martin
	...	@writingStatus: validé
	...	@requirements: SSS_TOME10_REQ_097
	...	@comment: repris de la campagne V1
	Lancer le scénario nominal
	Lancer le scénario nominal	${DELAI}

Rejouer la séquence opérateur 7
	Documentation	@requirements: ${exigences_cas_7}
	Vérifier l'affichage de l'IHM
	Lancer le scénario nominal

Contrôler les journaux 8
	Documentation	@author: M. Moreau
	...	@writingStatus: brouillon
	...	@requirements: SSS_TOME10_REQ_064 SSS_TOME10_REQ_032
	...	@comment: cas limite
	Couper puis rétablir la liaison	${DELAI}
	Provoquer le cas dégradé

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal

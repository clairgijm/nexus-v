*** Settings ***
Documentation	Fiche Robot du test SYS_INTER_TOME5_800.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	100 ms
${exigences_cas_1}	SSS_TOME5_REQ_076
${exigences_cas_2}	SSS_TOME6_REQ_061, SSS_TOME6_REQ_031
${base_cas_4}	SSS_TOME6_REQ_097
${exigences_cas_4}	${base_cas_4}
${exigences_cas_5}	SSS_TOME6_REQ_016,SSS_TOME5_REQ_076

*** Test Cases ***
Vérifier l'affichage de l'IHM 1
	Documentation	@requirements: ${exigences_cas_1}
	Provoquer le cas dégradé
	Vérifier l'affichage de l'IHM

Vérifier l'affichage de l'IHM 2
	Documentation	@requirements: ${exigences_cas_2}
	Lancer le scénario nominal
	Provoquer le cas dégradé

Vérifier l'affichage de l'IHM 3
	Documentation	@requirements: SSS_TOME6_REQ_031
	Vérifier l'affichage de l'IHM
	Vérifier l'affichage de l'IHM

Couper puis rétablir la liaison 4
	Documentation	@author: P. Durand
	...	@writingStatus: brouillon
	...	@requirements: ${exigences_cas_4}
	...	@comment: cas limite
	Rejouer la séquence opérateur	${DELAI}

Contrôler les journaux 5
	Documentation	@requirements: ${exigences_cas_5}
	Rejouer la séquence opérateur
	Vérifier l'affichage de l'IHM
	Provoquer le cas dégradé

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal

*** Settings ***
Documentation	Fiche Robot du test SYS_IHM_TOME4_005.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	100 ms
${exigences_cas_2}	SSS_TOME4_REQ_048,SSS_TOME4_REQ_036,SSS_TOME4_REQ_080,SSS_TOME4_REQ_015
${exigences_cas_3}	SSS_TOME4_REQ_092, SSS_TOME4_REQ_015

*** Test Cases ***
Contrôler les journaux 1
	Documentation	@requirements: SSS_TOME4_REQ_014 SSS_TOME4_REQ_025 SSS_TOME4_REQ_136 SSS_TOME4_REQ_118 SSS_TOME4_REQ_035 SSS_TOME4_REQ_036
	Contrôler les journaux
	Lancer le scénario nominal	${DELAI}

Lancer le scénario nominal 2
	Documentation	@author: L. Petit
	...	@writingStatus: validé
	...	@comment: repris de la campagne V1
	...	@requirements: ${exigences_cas_2}
	Rejouer la séquence opérateur	${DELAI}
	Provoquer le cas dégradé

Vérifier l'affichage de l'IHM 3
	Documentation	@requirements: ${exigences_cas_3} SSS_TOME4_REQ_035
	...	@author: J. Martin
	...	@writingStatus: en cours
	...	@comment: à rejouer après chaque livraison
	Vérifier l'affichage de l'IHM
	Couper puis rétablir la liaison
	Rejouer la séquence opérateur	${DELAI}

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal

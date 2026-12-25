*** Settings ***
Documentation	Fiche Robot du test SYS_PERF_TOME4_002.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	200 ms
${exigences_cas_2}	SSS_TOME4_REQ_028
${exigences_cas_6}	SSS_TOME4_REQ_066

*** Test Cases ***
Vérifier l'affichage de l'IHM 1
	Documentation	@requirements: SSS_TOME4_REQ_075 SSS_TOME4_REQ_013
	Rejouer la séquence opérateur

Couper puis rétablir la liaison 2
	Documentation	@author: M. Moreau
	...	@requirements: ${exigences_cas_2} SSS_TOME4_REQ_051
	...	@writingStatus: relu
	Provoquer le cas dégradé

Lancer le scénario nominal 3
	Documentation	@requirements: SSS_TOME4_REQ_042 SSS_TOME4_REQ_135
	Couper puis rétablir la liaison

Contrôler les journaux 4
	Documentation	@requirements: SSS_TOME4_REQ_103 SSS_TOME4_REQ_016 SSS_TOME4_REQ_042
	Couper puis rétablir la liaison
	Vérifier l'affichage de l'IHM
	Vérifier l'affichage de l'IHM

Contrôler les journaux 5
	Documentation	@author: P. Durand
	...	@writingStatus: brouillon
	...	@requirements: SSS_TOME4_REQ_058 SSS_TOME4_REQ_016
	Vérifier l'affichage de l'IHM	${DELAI}
	Vérifier l'affichage de l'IHM

Lancer le scénario nominal 6
	Documentation	@author: L. Petit
	...	@writingStatus: validé
	...	@comment: repris de la campagne V1
	...	@requirements: ${exigences_cas_6}
	Provoquer le cas dégradé

Couper puis rétablir la liaison 7
	Documentation	@requirements: SSS_TOME4_REQ_133 SSS_TOME4_REQ_013
	Rejouer la séquence opérateur
	Rejouer la séquence opérateur
	Provoquer le cas dégradé

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal

*** Settings ***
Documentation	Fiche Robot du test SYS_COM_FCT2_002.
Library	OperatingSystem
Resource	../commun/mots_cles.resource

*** Variables ***
${DELAI}	500 ms
${exigences_cas_1}	SSS_FCT2_REQ_100 SSS_FCT2_REQ_071 SSS_FCT2_REQ_132
${exigences_cas_4}	SSS_FCT2_REQ_043, SSS_FCT2_REQ_005

*** Test Cases ***
Vérifier l'affichage de l'IHM 1
	Documentation	@author: L. Petit
	...	@requirements: ${exigences_cas_1} SSS_FCT2_REQ_036
	...	@writingStatus: brouillon
	Rejouer la séquence opérateur
	Rejouer la séquence opérateur

Vérifier l'affichage de l'IHM 2
	Documentation	@author: M. Moreau
	...	@writingStatus: brouillon
	...	@requirements: SSS_FCT2_REQ_094 SSS_FCT2_REQ_078 SSS_FCT2_REQ_123 SSS_FCT2_REQ_043
	Lancer le scénario nominal

Provoquer le cas dégradé 3
	Documentation	@author: C. Bernard
	...	@requirements: SSS_FCT2_REQ_065 SSS_FCT2_REQ_056 SSS_FCT2_REQ_078
	...	@writingStatus: relu
	...	@comment: cas limite
	Lancer le scénario nominal
	Contrôler les journaux

Rejouer la séquence opérateur 4
	Documentation	@author: L. Petit
	...	@writingStatus: en cours
	...	@requirements: ${exigences_cas_4}
	Contrôler les journaux

Contrôler les journaux 5
	Documentation	@requirements: SSS_FCT2_REQ_077 SSS_FCT2_REQ_036 SSS_FCT2_REQ_132
	...	@author: L. Petit
	...	@writingStatus: validé
	...	@comment: à rejouer après chaque livraison
	Rejouer la séquence opérateur

Provoquer le cas dégradé 6
	Documentation	@requirements: SSS_FCT2_REQ_072 SSS_FCT2_REQ_014
	Contrôler les journaux

*** Keywords ***
Lancer le scénario nominal
	Log	scénario nominal

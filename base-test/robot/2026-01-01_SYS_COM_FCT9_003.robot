*** Settings ***
Documentation    Fiche Robot du test SYS_COM_FCT9_003.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    500 ms
${exigences_cas_5}    SSS_FCT9_REQ_109
${exigences_cas_12}    SSS_FCT9_REQ_009
${exigences_cas_13}    SSS_FCT9_REQ_067
${base_cas_14}    SSS_FCT9_REQ_099
${exigences_cas_14}    ${base_cas_14}

*** Test Cases ***
Rejouer la séquence opérateur 1
    Documentation    @requirements: SSS_FCT9_REQ_041 SSS_FCT9_REQ_110
    ...    @author: J. Martin
    ...    @writingStatus: relu
    ...    @comment: repris de la campagne V1
    Rejouer la séquence opérateur
    Contrôler les journaux
    Vérifier l'affichage de l'IHM

Couper puis rétablir la liaison 2
    Documentation    @requirements: SSS_FCT9_REQ_061
    ...    @author: M. Moreau
    ...    @writingStatus: validé
    Vérifier l'affichage de l'IHM    ${DELAI}
    Contrôler les journaux

Rejouer la séquence opérateur 3
    Documentation    @requirements: SSS_FCT9_REQ_063
    ...    @author: L. Petit
    ...    @writingStatus: validé
    ...    @comment: à rejouer après chaque livraison
    Rejouer la séquence opérateur

Contrôler les journaux 4
    Documentation    @author: C. Bernard
    ...    @requirements: SSS_FCT9_REQ_068 SSS_FCT9_REQ_061
    ...    @writingStatus: relu
    ...    @comment: cas limite
    Contrôler les journaux
    Contrôler les journaux    ${DELAI}

Couper puis rétablir la liaison 5
    Documentation    @requirements: ${exigences_cas_5}
    Lancer le scénario nominal    ${DELAI}

Provoquer le cas dégradé 6
    Documentation    @requirements: SSS_FCT9_REQ_046
    Lancer le scénario nominal    ${DELAI}
    Couper puis rétablir la liaison
    Lancer le scénario nominal

Couper puis rétablir la liaison 7
    Documentation    @requirements: SSS_FCT9_REQ_008
    Lancer le scénario nominal    ${DELAI}
    Rejouer la séquence opérateur
    Couper puis rétablir la liaison

Provoquer le cas dégradé 8
    Documentation    @requirements: SSS_FCT9_REQ_081 SSS_FCT9_REQ_008
    Provoquer le cas dégradé
    Couper puis rétablir la liaison    ${DELAI}
    Vérifier l'affichage de l'IHM    ${DELAI}

Provoquer le cas dégradé 9
    Documentation    @requirements: SSS_FCT9_REQ_110
    ...    @author: L. Petit
    ...    @writingStatus: validé
    ...    @comment: à rejouer après chaque livraison
    Vérifier l'affichage de l'IHM
    Couper puis rétablir la liaison    ${DELAI}
    Couper puis rétablir la liaison    ${DELAI}

Provoquer le cas dégradé 10
    Documentation    @author: P. Durand
    ...    @writingStatus: relu
    ...    @comment: à rejouer après chaque livraison
    ...    @requirements: SSS_FCT9_REQ_059
    Lancer le scénario nominal    ${DELAI}
    Lancer le scénario nominal    ${DELAI}
    Rejouer la séquence opérateur    ${DELAI}

Contrôler les journaux 11
    Documentation    @requirements: SSS_FCT9_REQ_011
    Rejouer la séquence opérateur
    Couper puis rétablir la liaison
    Vérifier l'affichage de l'IHM    ${DELAI}

Rejouer la séquence opérateur 12
    Documentation    @requirements: ${exigences_cas_12}
    Provoquer le cas dégradé
    Vérifier l'affichage de l'IHM    ${DELAI}
    Lancer le scénario nominal

Lancer le scénario nominal 13
    Documentation    @requirements: ${exigences_cas_13}
    Vérifier l'affichage de l'IHM
    Contrôler les journaux    ${DELAI}
    Provoquer le cas dégradé    ${DELAI}

Contrôler les journaux 14
    Documentation    @requirements: ${exigences_cas_14} SSS_FCT9_REQ_068
    Provoquer le cas dégradé
    Provoquer le cas dégradé    ${DELAI}
    Contrôler les journaux

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal

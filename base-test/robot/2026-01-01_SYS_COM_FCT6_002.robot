*** Settings ***
Documentation    Fiche Robot du test SYS_COM_FCT6_002.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    500 ms
${exigences_cas_1}    SSS_FCT6_REQ_101
${base_cas_2}    SSS_FCT6_REQ_005
${exigences_cas_2}    ${base_cas_2}
${exigences_cas_3}    SSS_FCT6_REQ_094, SSS_FCT6_REQ_097
${exigences_cas_5}    SSS_FCT6_REQ_007, SSS_FCT6_REQ_042
${exigences_cas_8}    SSS_FCT6_REQ_097,SSS_FCT6_REQ_094
${exigences_cas_9}    SSS_FCT6_REQ_102

*** Test Cases ***
Provoquer le cas dégradé 1
    Documentation    @requirements: ${exigences_cas_1}
    Vérifier l'affichage de l'IHM
    Lancer le scénario nominal
    Vérifier l'affichage de l'IHM

Couper puis rétablir la liaison 2
    Documentation    @requirements: ${exigences_cas_2}
    Couper puis rétablir la liaison
    Contrôler les journaux
    Contrôler les journaux    ${DELAI}

Contrôler les journaux 3
    Documentation    @author: P. Durand
    ...    @writingStatus: brouillon
    ...    @requirements: ${exigences_cas_3}
    ...    @comment: à rejouer après chaque livraison
    Lancer le scénario nominal
    Contrôler les journaux    ${DELAI}

Provoquer le cas dégradé 4
    Documentation    @requirements: SSS_FCT6_REQ_106
    ...    @author: C. Bernard
    ...    @writingStatus: relu
    ...    @comment: cas limite
    Provoquer le cas dégradé
    Rejouer la séquence opérateur
    Rejouer la séquence opérateur

Lancer le scénario nominal 5
    Documentation    @requirements: ${exigences_cas_5}
    ...    @author: C. Bernard
    ...    @writingStatus: en cours
    Vérifier l'affichage de l'IHM

Vérifier l'affichage de l'IHM 6
    Documentation    @author: J. Martin
    ...    @requirements: SSS_FCT6_REQ_049
    ...    @writingStatus: en cours
    Rejouer la séquence opérateur

Contrôler les journaux 7
    Documentation    @author: C. Bernard
    ...    @requirements: SSS_FCT6_REQ_076 SSS_FCT6_REQ_005
    ...    @writingStatus: validé
    Lancer le scénario nominal
    Couper puis rétablir la liaison    ${DELAI}
    Vérifier l'affichage de l'IHM

Vérifier l'affichage de l'IHM 8
    Documentation    @author: M. Moreau
    ...    @requirements: ${exigences_cas_8}
    ...    @writingStatus: validé
    Lancer le scénario nominal
    Rejouer la séquence opérateur    ${DELAI}

Contrôler les journaux 9
    Documentation    @requirements: ${exigences_cas_9}
    Lancer le scénario nominal

Provoquer le cas dégradé 10
    Documentation    @author: J. Martin
    ...    @requirements: SSS_FCT6_REQ_042
    ...    @writingStatus: relu
    ...    @comment: cas limite
    Contrôler les journaux
    Rejouer la séquence opérateur    ${DELAI}

Vérifier l'affichage de l'IHM 11
    Documentation    @author: M. Moreau
    ...    @writingStatus: en cours
    ...    @requirements: SSS_FCT6_REQ_071
    Vérifier l'affichage de l'IHM

Lancer le scénario nominal 12
    Documentation    @requirements: SSS_FCT6_REQ_103
    ...    @author: L. Petit
    ...    @writingStatus: brouillon
    ...    @comment: à rejouer après chaque livraison
    Rejouer la séquence opérateur    ${DELAI}
    Contrôler les journaux

Vérifier l'affichage de l'IHM 13
    Documentation    @requirements: SSS_FCT6_REQ_026
    Contrôler les journaux    ${DELAI}

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal

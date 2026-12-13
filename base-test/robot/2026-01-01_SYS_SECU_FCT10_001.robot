*** Settings ***
Documentation    Fiche Robot du test SYS_SECU_FCT10_001.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    500 ms
${exigences_cas_2}    SSS_FCT10_REQ_079, SSS_FCT10_REQ_084
${exigences_cas_3}    SSS_FCT10_REQ_034
${exigences_cas_4}    SSS_FCT10_REQ_020
${base_cas_5}    SSS_FCT10_REQ_003
${exigences_cas_5}    ${base_cas_5}
${exigences_cas_6}    SSS_FCT10_REQ_062
${exigences_cas_7}    SSS_FCT10_REQ_084

*** Test Cases ***
Provoquer le cas dégradé 1
    Documentation    @requirements: SSS_FCT10_REQ_051
    Couper puis rétablir la liaison    ${DELAI}
    Lancer le scénario nominal

Vérifier l'affichage de l'IHM 2
    Documentation    @requirements: ${exigences_cas_2}
    Vérifier l'affichage de l'IHM

Rejouer la séquence opérateur 3
    Documentation    @requirements: ${exigences_cas_3} SSS_FCT10_REQ_003
    ...    @author: J. Martin
    ...    @writingStatus: en cours
    Lancer le scénario nominal

Couper puis rétablir la liaison 4
    Documentation    @requirements: ${exigences_cas_4}
    Contrôler les journaux
    Provoquer le cas dégradé
    Couper puis rétablir la liaison

Vérifier l'affichage de l'IHM 5
    Documentation    @requirements: ${exigences_cas_5} SSS_FCT10_REQ_052
    ...    @author: J. Martin
    ...    @writingStatus: relu
    ...    @comment: cas limite
    Contrôler les journaux
    Couper puis rétablir la liaison

Vérifier l'affichage de l'IHM 6
    Documentation    @author: J. Martin
    ...    @writingStatus: relu
    ...    @comment: dépend du simulateur
    ...    @requirements: ${exigences_cas_6}
    Lancer le scénario nominal    ${DELAI}
    Contrôler les journaux
    Provoquer le cas dégradé

Couper puis rétablir la liaison 7
    Documentation    @author: P. Durand
    ...    @requirements: ${exigences_cas_7}
    ...    @writingStatus: relu
    Contrôler les journaux
    Couper puis rétablir la liaison

Couper puis rétablir la liaison 8
    Documentation    @author: P. Durand
    ...    @writingStatus: relu
    ...    @requirements: SSS_FCT10_REQ_101 SSS_FCT10_REQ_030
    Contrôler les journaux
    Provoquer le cas dégradé
    Lancer le scénario nominal

Rejouer la séquence opérateur 9
    Documentation    @author: L. Petit
    ...    @requirements: SSS_FCT10_REQ_064 SSS_FCT10_REQ_101
    ...    @writingStatus: relu
    Lancer le scénario nominal
    Provoquer le cas dégradé

Rejouer la séquence opérateur 10
    Documentation    @author: P. Durand
    ...    @writingStatus: validé
    ...    @requirements: SSS_FCT10_REQ_085
    Lancer le scénario nominal    ${DELAI}
    Provoquer le cas dégradé    ${DELAI}
    Vérifier l'affichage de l'IHM

Rejouer la séquence opérateur 11
    Documentation    @author: L. Petit
    ...    @writingStatus: en cours
    ...    @requirements: SSS_FCT10_REQ_083
    ...    @comment: repris de la campagne V1
    Provoquer le cas dégradé    ${DELAI}

Rejouer la séquence opérateur 12
    Documentation    @author: P. Durand
    ...    @writingStatus: validé
    ...    @requirements: SSS_FCT10_REQ_030
    ...    @comment: dépend du simulateur
    Lancer le scénario nominal    ${DELAI}

Couper puis rétablir la liaison 13
    Documentation    @author: M. Moreau
    ...    @writingStatus: relu
    ...    @requirements: SSS_FCT10_REQ_025
    Contrôler les journaux    ${DELAI}
    Rejouer la séquence opérateur
    Rejouer la séquence opérateur

Contrôler les journaux 14
    Documentation    @requirements: SSS_FCT10_REQ_068
    Provoquer le cas dégradé

Rejouer la séquence opérateur 15
    Documentation    @author: M. Moreau
    ...    @requirements: SSS_FCT10_REQ_086
    ...    @writingStatus: relu
    Couper puis rétablir la liaison
    Lancer le scénario nominal
    Contrôler les journaux    ${DELAI}

Couper puis rétablir la liaison 16
    Documentation    @author: J. Martin
    ...    @requirements: SSS_FCT10_REQ_052
    ...    @writingStatus: relu
    ...    @comment: à rejouer après chaque livraison
    Provoquer le cas dégradé
    Rejouer la séquence opérateur
    Lancer le scénario nominal

Couper puis rétablir la liaison 17
    Documentation    @requirements: SSS_FCT10_REQ_019
    ...    @author: L. Petit
    ...    @writingStatus: brouillon
    ...    @comment: à rejouer après chaque livraison
    Lancer le scénario nominal
    Rejouer la séquence opérateur

Couper puis rétablir la liaison 18
    Documentation    @requirements: SSS_FCT10_REQ_027
    ...    @author: M. Moreau
    ...    @writingStatus: en cours
    Vérifier l'affichage de l'IHM
    Rejouer la séquence opérateur    ${DELAI}

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal

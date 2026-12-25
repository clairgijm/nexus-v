*** Settings ***
Documentation    Fiche Robot du test SYS_SECU_TOME1_002.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${exigences_cas_2}    SSS_TOME1_REQ_100
${exigences_cas_5}    SSS_TOME1_REQ_086
${exigences_cas_6}    SSS_TOME1_REQ_082
${exigences_cas_10}    SSS_TOME1_REQ_117

*** Test Cases ***
Rejouer la séquence opérateur 1
    Documentation    @requirements: SSS_TOME1_REQ_131
    ...    @author: P. Durand
    ...    @writingStatus: en cours
    Provoquer le cas dégradé
    Contrôler les journaux

Vérifier l'affichage de l'IHM 2
    Documentation    @requirements: ${exigences_cas_2}
    ...    @author: C. Bernard
    ...    @writingStatus: relu
    ...    @comment: à rejouer après chaque livraison
    Contrôler les journaux
    Lancer le scénario nominal    ${DELAI}
    Lancer le scénario nominal

Couper puis rétablir la liaison 3
    Documentation    @requirements: SSS_TOME1_REQ_127
    Rejouer la séquence opérateur
    Provoquer le cas dégradé
    Provoquer le cas dégradé

Couper puis rétablir la liaison 4
    Documentation    @requirements: SSS_TOME1_REQ_071
    Provoquer le cas dégradé

Rejouer la séquence opérateur 5
    Documentation    @requirements: ${exigences_cas_5}
    Couper puis rétablir la liaison
    Lancer le scénario nominal    ${DELAI}

Contrôler les journaux 6
    Documentation    @author: C. Bernard
    ...    @requirements: ${exigences_cas_6} SSS_TOME1_REQ_128
    ...    @writingStatus: brouillon
    Rejouer la séquence opérateur
    Provoquer le cas dégradé    ${DELAI}
    Vérifier l'affichage de l'IHM

Couper puis rétablir la liaison 7
    Documentation    @author: J. Martin
    ...    @requirements: SSS_TOME1_REQ_077
    ...    @writingStatus: en cours
    Provoquer le cas dégradé    ${DELAI}

Contrôler les journaux 8
    Documentation    @requirements: SSS_TOME1_REQ_042
    Contrôler les journaux
    Rejouer la séquence opérateur
    Couper puis rétablir la liaison

Rejouer la séquence opérateur 9
    Documentation    @author: L. Petit
    ...    @requirements: SSS_TOME1_REQ_064 SSS_TOME1_REQ_135
    ...    @writingStatus: en cours
    ...    @comment: repris de la campagne V1
    Vérifier l'affichage de l'IHM    ${DELAI}
    Lancer le scénario nominal    ${DELAI}
    Couper puis rétablir la liaison

Couper puis rétablir la liaison 10
    Documentation    @requirements: ${exigences_cas_10}
    Lancer le scénario nominal
    Contrôler les journaux    ${DELAI}

Rejouer la séquence opérateur 11
    Documentation    @author: C. Bernard
    ...    @requirements: SSS_TOME1_REQ_048
    ...    @writingStatus: en cours
    ...    @comment: dépend du simulateur
    Lancer le scénario nominal
    Vérifier l'affichage de l'IHM
    Lancer le scénario nominal

Couper puis rétablir la liaison 12
    Documentation    @requirements: SSS_TOME1_REQ_128
    ...    @author: P. Durand
    ...    @writingStatus: relu
    ...    @comment: à rejouer après chaque livraison
    Rejouer la séquence opérateur

Lancer le scénario nominal 13
    Documentation    @author: M. Moreau
    ...    @writingStatus: brouillon
    ...    @requirements: SSS_TOME1_REQ_135 SSS_TOME1_REQ_082
    Lancer le scénario nominal
    Contrôler les journaux

Provoquer le cas dégradé 14
    Documentation    @author: M. Moreau
    ...    @requirements: SSS_TOME1_REQ_089 SSS_TOME1_REQ_071
    ...    @writingStatus: en cours
    Provoquer le cas dégradé

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal

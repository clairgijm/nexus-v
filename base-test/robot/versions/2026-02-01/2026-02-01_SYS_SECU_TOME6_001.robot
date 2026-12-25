*** Settings ***
Documentation    @title: Fiche Robot du test SYS_SECU_TOME6_001
...    @author: M. Moreau
...    @writingStatus: validé
...    @requirements: ${exigences_cas_1}, SSS_TOME6_REQ_135, ${exigences_cas_3}, SSS_TOME6_REQ_024,
...    SSS_TOME6_REQ_004, SSS_TOME6_REQ_127, ${exigences_cas_6}, SSS_TOME6_REQ_006,
...    SSS_TOME6_REQ_110, SSS_TOME6_REQ_031, SSS_TOME6_REQ_019, SSS_TOME6_REQ_051,
...    SSS_TOME6_REQ_077, SSS_TOME6_REQ_108, SSS_TOME6_REQ_029
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    500 ms
${exigences_cas_1}    SSS_TOME6_REQ_078
${exigences_cas_2}    SSS_TOME6_REQ_135
${exigences_cas_3}    SSS_TOME6_REQ_127,SSS_TOME6_REQ_031
${exigences_cas_6}    SSS_TOME6_REQ_106

*** Test Cases ***
Couper puis rétablir la liaison 1
    Couper puis rétablir la liaison
    Lancer le scénario nominal    requirements=${exigences_cas_1}

Provoquer le cas dégradé 2
    Vérifier l'affichage de l'IHM    requirements=${exigences_cas_2}
    Lancer le scénario nominal    ${DELAI}

Rejouer la séquence opérateur 3
    Vérifier l'affichage de l'IHM
    ...    requirements=${exigences_cas_3}    mode=nominal

Lancer le scénario nominal 4
    Provoquer le cas dégradé
    Lancer le scénario nominal    requirements=SSS_TOME6_REQ_024

Provoquer le cas dégradé 5
    Provoquer le cas dégradé
    ...    requirements=SSS_TOME6_REQ_004, SSS_TOME6_REQ_127
    Provoquer le cas dégradé
    Lancer le scénario nominal    ${DELAI}

Vérifier l'affichage de l'IHM 6
    Provoquer le cas dégradé    ${DELAI}    requirements=${exigences_cas_6}

Contrôler les journaux 7
    Rejouer la séquence opérateur
    Vérifier l'affichage de l'IHM    ${DELAI}
    Contrôler les journaux
    ...    requirements=SSS_TOME6_REQ_006    retries=3

Vérifier l'affichage de l'IHM 8
    Provoquer le cas dégradé    ${DELAI}    requirements=SSS_TOME6_REQ_110

Lancer le scénario nominal 9
    Lancer le scénario nominal
    Couper puis rétablir la liaison
    Lancer le scénario nominal    requirements=SSS_TOME6_REQ_031,SSS_TOME6_REQ_019

Lancer le scénario nominal 10
    Rejouer la séquence opérateur    ${DELAI}
    Rejouer la séquence opérateur    requirements=SSS_TOME6_REQ_051,SSS_TOME6_REQ_004    retries=3

Provoquer le cas dégradé 11
    Rejouer la séquence opérateur
    Vérifier l'affichage de l'IHM
    Provoquer le cas dégradé
    ...    requirements=SSS_TOME6_REQ_077

Contrôler les journaux 12
    Couper puis rétablir la liaison
    ...    requirements=SSS_TOME6_REQ_108
    Provoquer le cas dégradé

Couper puis rétablir la liaison 13
    Provoquer le cas dégradé    requirements=SSS_TOME6_REQ_029    retries=3
    Provoquer le cas dégradé

Contrôler les journaux 14
    Couper puis rétablir la liaison
    ...    requirements=SSS_TOME6_REQ_019    mode=nominal
    Lancer le scénario nominal
    Vérifier l'affichage de l'IHM

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal

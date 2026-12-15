cmake_minimum_required(VERSION 3.16)
project(GOLD168 VERSION 1.0.0 LANGUAGES C)
include(GNUInstallDirs)
include(CMakePackageConfigHelpers)
find_package(OpenSSL REQUIRED COMPONENTS Crypto)
option(BUILD_SHARED_LIBS "Build shared reference library" OFF)
add_library(gold168 reference/gold168.c)
add_library(GOLD168::gold168 ALIAS gold168)
target_include_directories(gold168 PUBLIC
  $<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/reference>
  $<INSTALL_INTERFACE:${CMAKE_INSTALL_INCLUDEDIR}>)
target_link_libraries(gold168 PUBLIC OpenSSL::Crypto)
set_target_properties(gold168 PROPERTIES C_STANDARD 99 C_STANDARD_REQUIRED ON WINDOWS_EXPORT_ALL_SYMBOLS ON)
add_executable(gold168_example example.c)
target_link_libraries(gold168_example PRIVATE GOLD168::gold168)
include(CTest)
if(BUILD_TESTING)
  add_test(NAME gold168_reference_roundtrip COMMAND gold168_example)
endif()
install(TARGETS gold168 EXPORT GOLD168Targets
  ARCHIVE DESTINATION ${CMAKE_INSTALL_LIBDIR}
  LIBRARY DESTINATION ${CMAKE_INSTALL_LIBDIR}
  RUNTIME DESTINATION ${CMAKE_INSTALL_BINDIR})
install(FILES reference/gold168.h DESTINATION ${CMAKE_INSTALL_INCLUDEDIR})
set(config_dir ${CMAKE_INSTALL_LIBDIR}/cmake/GOLD168)
configure_package_config_file(cmake/GOLD168Config.cmake.in
  ${CMAKE_CURRENT_BINARY_DIR}/GOLD168Config.cmake
  INSTALL_DESTINATION ${config_dir})
write_basic_package_version_file(${CMAKE_CURRENT_BINARY_DIR}/GOLD168ConfigVersion.cmake
  VERSION ${PROJECT_VERSION} COMPATIBILITY ExactVersion)
install(EXPORT GOLD168Targets NAMESPACE GOLD168:: DESTINATION ${config_dir})
install(FILES ${CMAKE_CURRENT_BINARY_DIR}/GOLD168Config.cmake
  ${CMAKE_CURRENT_BINARY_DIR}/GOLD168ConfigVersion.cmake DESTINATION ${config_dir})

install(FILES LICENSE DESTINATION ${CMAKE_INSTALL_DATADIR}/licenses/GOLD168)
